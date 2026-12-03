"""EEG inference and recording-upload routes."""

import io
import math
import os
import re
import tempfile
from pathlib import Path

import mne
import numpy as np
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from app.ai.inference import predict_eeg
from app.agent.intent_workflow import process_intent_sequence
from app.core.auth import get_current_user
from app.database.repositories.analysis import create_analysis_result
from app.database.repositories.eeg import create_eeg_record
from app.database.repositories.sessions import get_session_for_user
from app.schemas.eeg import EEGPredictionResponse, EEGUploadResponse, EEGWindowPredictionSchema, EEGWindowRequest
from app.schemas.intent import IntentEventSchema
from app.temporal_engine.session_service import session_temporal_service

router = APIRouter(prefix="/eeg", tags=["EEG"])
MAX_RECORDING_BYTES = 64 * 1024 * 1024
REQUIRED_SAMPLE_RATE = 250


def _read_csv_recording(payload: bytes) -> np.ndarray:
    try:
        matrix = np.loadtxt(
            io.StringIO(payload.decode("utf-8-sig")),
            delimiter=",",
            dtype=np.float32,
            comments="#",
        )
    except (UnicodeDecodeError, ValueError) as exc:
        raise ValueError("CSV must contain numeric samples without a header.") from exc

    if matrix.ndim != 2:
        raise ValueError("CSV must be a 2D numeric matrix.")
    if matrix.shape[0] == 20:
        eeg_data = matrix
    elif matrix.shape[1] == 20:
        eeg_data = matrix.T
    else:
        raise ValueError("CSV must have 20 channels in rows or columns.")
    return np.asarray(eeg_data, dtype=np.float32)


def _normalize_channel_name(name: str) -> str:
    normalized = name.strip().casefold()
    normalized = re.sub(r"^eeg[\s:_-]+", "", normalized)
    normalized = re.sub(r"[\s_-]+(?:ref|le|re|avg|linked|ar)$", "", normalized)
    return normalized.strip()


def _read_edf_or_bdf_recording(payload: bytes, extension: str) -> np.ndarray:
    temporary_path = None
    raw = None
    try:
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temporary_file:
            temporary_file.write(payload)
            temporary_path = temporary_file.name

        if extension == ".edf":
            raw = mne.io.read_raw_edf(temporary_path, preload=True, verbose="ERROR")
        else:
            raw = mne.io.read_raw_bdf(temporary_path, preload=True, verbose="ERROR")

        sample_rate = float(raw.info["sfreq"])
        if not math.isclose(sample_rate, REQUIRED_SAMPLE_RATE, rel_tol=0.0, abs_tol=1e-6):
            raise ValueError(f"Recording must be sampled at {REQUIRED_SAMPLE_RATE} Hz; got {sample_rate:g} Hz.")

        from app.ai.preprocessing import EXPECTED_CHANNELS

        required_channels = {name.casefold() for name in EXPECTED_CHANNELS}
        names_by_normalized: dict[str, str] = {}
        for channel_name in raw.ch_names:
            normalized = _normalize_channel_name(channel_name)
            if normalized not in required_channels:
                continue
            if normalized in names_by_normalized:
                raise ValueError(f"Recording has ambiguous channel labels for '{channel_name}'.")
            names_by_normalized[normalized] = channel_name

        missing = [name for name in EXPECTED_CHANNELS if name.casefold() not in names_by_normalized]
        if missing:
            raise ValueError("Recording is missing required EEG channels: " + ", ".join(missing))

        ordered_names = [names_by_normalized[name.casefold()] for name in EXPECTED_CHANNELS]
        return np.asarray(raw.get_data(picks=ordered_names), dtype=np.float32)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("Unable to read the selected EDF/BDF recording.") from exc
    finally:
        if raw is not None:
            raw.close()
        if temporary_path is not None:
            try:
                os.remove(temporary_path)
            except OSError:
                pass


def _parse_recording(payload: bytes, file_name: str) -> np.ndarray:
    extension = Path(file_name).suffix.casefold()
    if extension == ".csv":
        eeg_data = _read_csv_recording(payload)
    elif extension in {".edf", ".bdf"}:
        eeg_data = _read_edf_or_bdf_recording(payload, extension)
    else:
        raise ValueError("Supported recording formats are .edf, .bdf, and numeric .csv.")

    if eeg_data.shape[0] != 20:
        raise ValueError("Recording must contain exactly 20 EEG channels.")
    if eeg_data.shape[1] < 1000:
        raise ValueError("Recording must contain at least 1000 samples per channel.")
    if not np.isfinite(eeg_data).all():
        raise ValueError("Recording contains non-finite sample values.")
    return eeg_data


async def _read_limited_request_body(request: Request) -> bytes:
    chunks = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > MAX_RECORDING_BYTES:
            raise HTTPException(status_code=413, detail="Recording exceeds the 64 MiB upload limit.")
        chunks.append(chunk)
    if not chunks:
        raise HTTPException(status_code=400, detail="Recording file is empty.")
    return b"".join(chunks)


def _validate_owned_active_session(session_id: str, user_id: str) -> None:
    try:
        session = get_session_for_user(session_id, user_id, active_only=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id.") from exc
    if session is None:
        raise HTTPException(status_code=404, detail="Active session not found.")


def _process_uploaded_recording(user_id: str, session_id: str, file_name: str, eeg_data: np.ndarray, room_id: str = "room_default") -> EEGUploadResponse:
    prediction = EEGPredictionResponse(**predict_eeg(eeg_data[:, :1000]))
    record = create_eeg_record(
        user_id=user_id,
        session_id=session_id,
        file_name=file_name,
        prediction=prediction.prediction,
        confidence=prediction.confidence,
    )
    analysis = create_analysis_result(
        user_id=user_id,
        session_id=session_id,
        eeg_record_id=record["_id"],
        predicted_intention=prediction.prediction,
        confidence=prediction.confidence,
        extracted_features={
            "class_id": prediction.class_id,
            "left_probability": prediction.left_probability,
            "right_probability": prediction.right_probability,
            "sampling_rate": REQUIRED_SAMPLE_RATE,
            "sample_count": int(eeg_data.shape[1]),
            "source_file": file_name,
        },
    )
    session_temporal_service.reset(user_id, session_id)
    window_predictions, intent_sequence, _, temporal_events, block_confidences = session_temporal_service.process(
        user_id=user_id,
        session_id=session_id,
        eeg_data=eeg_data,
        eeg_record_id=record["_id"],
        sampling_rate=REQUIRED_SAMPLE_RATE,
        end_of_stream=True,
    )
    intent_events = [
        IntentEventSchema(
            event_id=item.event_id,
            session_id=session_id,
            intent=item.event.intent,
            confidence=item.event.confidence,
            source_window_index=item.event.source_window_index,
            start_time=item.event.start_time,
            end_time=item.event.end_time,
            event_type=item.event.event_type,
            transition_from=item.event.transition_from,
        )
        for item in temporal_events
    ]
    workflow_result = process_intent_sequence(
        user_id, session_id, intent_sequence, room_id, block_confidences
    )
    return EEGUploadResponse(
        prediction=prediction.prediction,
        class_id=prediction.class_id,
        left_probability=prediction.left_probability,
        right_probability=prediction.right_probability,
        confidence=prediction.confidence,
        eeg_record_id=record["_id"],
        analysis_result_id=analysis["_id"],
        sample_count=int(eeg_data.shape[1]),
        window_predictions=[EEGWindowPredictionSchema(**vars(item)) for item in window_predictions],
        intent_sequence=intent_sequence,
        block_confidences=block_confidences,
        intent_events=intent_events,
        workflow_result=workflow_result,
    )


@router.post("/predict", response_model=EEGPredictionResponse)
def predict(request: EEGWindowRequest, current_user=Depends(get_current_user)):
    """Run EEGNeX inference on one exact 20 x 1000 EEG window.

    The session belongs to the authenticated user, and the prediction is
    persisted with that user and session context.
    """
    user_id = str(current_user["_id"])
    try:
        request.validate_shape()
        _validate_owned_active_session(request.session_id, user_id)
        result = predict_eeg(request.eeg_data)

        response = EEGPredictionResponse(**result)

        record = create_eeg_record(
            user_id=user_id,
            session_id=request.session_id,
            file_name=request.file_name or "eeg_window",
            prediction=response.prediction,
            confidence=response.confidence,
        )
        analysis = create_analysis_result(
            user_id=user_id,
            session_id=request.session_id,
            eeg_record_id=record["_id"],
            predicted_intention=response.prediction,
            confidence=response.confidence,
            extracted_features={
                "class_id": response.class_id,
                "left_probability": response.left_probability,
                "right_probability": response.right_probability,
                "sampling_rate": request.sampling_rate,
            },
        )
        response.eeg_record_id = record["_id"]
        response.analysis_result_id = analysis["_id"]

        return response
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="EEG inference or persistence failed.") from exc


@router.post("/upload", response_model=EEGUploadResponse)
async def upload_eeg_recording(
    request: Request,
    file_name: str = Query(..., min_length=1, max_length=255),
    session_id: str = Query(..., min_length=1),
    room_id: str = Query(default="room_default", min_length=1, max_length=100),
    current_user=Depends(get_current_user),
):
    """Parse an EDF/BDF or strict numeric CSV recording and process it."""
    user_id = str(current_user["_id"])
    _validate_owned_active_session(session_id, user_id)
    payload = await _read_limited_request_body(request)
    try:
        eeg_data = await run_in_threadpool(_parse_recording, payload, Path(file_name).name)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        return await run_in_threadpool(
            _process_uploaded_recording,
            user_id,
            session_id,
            Path(file_name).name,
            eeg_data,
            room_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Recording inference or persistence failed.") from exc
