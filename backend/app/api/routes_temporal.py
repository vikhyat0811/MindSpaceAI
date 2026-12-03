"""Session-scoped sliding-window intent processing endpoints."""

import numpy as np
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.auth import get_current_user
from app.agent.intent_workflow import process_intent_sequence
from app.database.connection import get_database
from app.database.repositories.sessions import get_session_for_user
from app.schemas.eeg import EEGWindowPredictionSchema
from app.schemas.intent import IntentEventSchema
from app.temporal_engine.session_service import session_temporal_service
from app.schemas.workflow import IntentWorkflowResult


router = APIRouter(prefix="/temporal", tags=["Temporal Engine"])


class TemporalProcessResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    window_predictions: list[EEGWindowPredictionSchema]
    intent_sequence: list[str]
    complete_intent_sequence: list[str]
    block_confidences: list[float]
    intent_events: list[IntentEventSchema]
    workflow_result: IntentWorkflowResult | None = None


class TemporalChunkRequest(BaseModel):
    """Continuous EEG chunk in channel-first [20][N] format."""

    model_config = ConfigDict(extra="forbid")

    eeg_data: list[list[float]] = Field(..., description="Continuous EEG chunk in [20][N] channel-first format.")
    sampling_rate: int = 250
    session_id: str = Field(..., min_length=1)
    room_id: str = Field(default="room_default", min_length=1, max_length=100)
    eeg_record_id: str | None = None
    end_of_stream: bool = False

    def validate_input(self) -> None:
        if len(self.eeg_data) != 20:
            raise ValueError(f"Expected 20 channels, got {len(self.eeg_data)}.")
        if self.sampling_rate != 250:
            raise ValueError(f"Expected sampling rate 250 Hz, got {self.sampling_rate}.")
        lengths = {len(channel) for channel in self.eeg_data}
        if len(lengths) != 1:
            raise ValueError("All EEG channels must contain the same number of samples.")
        if not lengths or next(iter(lengths)) == 0:
            raise ValueError("EEG chunk must contain at least one sample.")


class TemporalResetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(..., min_length=1)


def _validated_active_session(session_id: str, user_id: str) -> dict:
    try:
        session = get_session_for_user(session_id, user_id, active_only=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id.") from exc
    if session is None:
        raise HTTPException(status_code=404, detail="Active session not found.")
    return session


def _validate_eeg_record(record_id: str, session_id: str, user_id: str) -> None:
    try:
        record_object_id = ObjectId(record_id)
        session_object_id = ObjectId(session_id)
    except (InvalidId, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Invalid EEG record or session ID.") from exc
    record = get_database()["eeg_records"].find_one({
        "_id": record_object_id,
        "userId": ObjectId(user_id),
        "sessionId": session_object_id,
    })
    if record is None:
        raise HTTPException(status_code=404, detail="EEG record not found for this session.")


@router.post("/process", response_model=TemporalProcessResponse)
def process_chunk(
    request: TemporalChunkRequest,
    current_user=Depends(get_current_user),
):
    try:
        request.validate_input()
        user_id = str(current_user["_id"])
        _validated_active_session(request.session_id, user_id)
        if request.eeg_record_id:
            _validate_eeg_record(request.eeg_record_id, request.session_id, user_id)

        window_predictions, intent_sequence, complete_intent_sequence, events, block_confidences = session_temporal_service.process(
            user_id=user_id,
            session_id=request.session_id,
            eeg_data=np.asarray(request.eeg_data, dtype=np.float32),
            eeg_record_id=request.eeg_record_id,
            sampling_rate=request.sampling_rate,
            end_of_stream=request.end_of_stream,
        )
        response_events = []
        for persisted_event in events:
            event = persisted_event.event
            response_events.append(
                IntentEventSchema(
                    event_id=persisted_event.event_id,
                    session_id=request.session_id,
                    intent=event.intent,
                    confidence=event.confidence,
                    source_window_index=event.source_window_index,
                    start_time=event.start_time,
                    end_time=event.end_time,
                    event_type=event.event_type,
                    transition_from=event.transition_from,
                )
            )
        workflow_result = (
            process_intent_sequence(
                user_id, request.session_id, complete_intent_sequence, request.room_id, block_confidences
            )
            if request.end_of_stream
            else None
        )
        return TemporalProcessResponse(
            window_predictions=[EEGWindowPredictionSchema(**vars(item)) for item in window_predictions],
            intent_sequence=intent_sequence,
            complete_intent_sequence=complete_intent_sequence,
            block_confidences=block_confidences,
            intent_events=response_events,
            workflow_result=workflow_result,
        )
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Temporal processing failed.") from exc


@router.post("/reset", status_code=204)
def reset_temporal_engine(
    request: TemporalResetRequest,
    current_user=Depends(get_current_user),
) -> None:
    user_id = str(current_user["_id"])
    _validated_active_session(request.session_id, user_id)
    session_temporal_service.reset(user_id, request.session_id)
