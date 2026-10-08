"""Sliding Window & Intent Temporal Engine API routes."""

from uuid import uuid4

import numpy as np
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.database.repositories.analysis import create_analysis_result
from app.schemas.intent import IntentEventSchema
from app.temporal_engine.engine import TemporalEngine

router = APIRouter(prefix="/temporal", tags=["Temporal Engine"])


class TemporalChunkRequest(BaseModel):
    """Continuous EEG chunk in channel-first [20][N] format."""

    model_config = ConfigDict(extra="forbid")

    eeg_data: list[list[float]] = Field(..., description="Continuous EEG chunk in [20][N] channel-first format.")
    sampling_rate: int = 250
    user_id: str | None = None
    session_id: str | None = None
    eeg_record_id: str | None = None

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
        if any(bool(value) for value in (self.user_id, self.session_id, self.eeg_record_id)) and not all(
            (self.user_id, self.session_id, self.eeg_record_id)
        ):
            raise ValueError("user_id, session_id and eeg_record_id must be supplied together for persistence.")


# Existing process-local engine is preserved. Session-scoped engines remain a
# future integration concern and are not changed by MongoDB persistence.
temporal_engine = TemporalEngine()


@router.post("/process", response_model=list[IntentEventSchema])
def process_chunk(request: TemporalChunkRequest):
    """Push a continuous EEG chunk through the temporal engine."""
    try:
        request.validate_input()
        events = temporal_engine.push(np.asarray(request.eeg_data, dtype=np.float32))

        response_events = []
        for event in events:
            event_id = str(uuid4())
            if request.user_id and request.session_id and request.eeg_record_id:
                create_analysis_result(
                    user_id=request.user_id,
                    session_id=request.session_id,
                    eeg_record_id=request.eeg_record_id,
                    predicted_intention=event.intent,
                    confidence=event.confidence,
                    extracted_features={
                        "event_id": event_id,
                        "event_type": event.event_type,
                        "source_window_index": event.source_window_index,
                        "start_time": event.start_time,
                        "end_time": event.end_time,
                        "transition_from": event.transition_from,
                        "sampling_rate": request.sampling_rate,
                    },
                )

            response_events.append(
                IntentEventSchema(
                    event_id=event_id,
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

        return response_events
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Temporal persistence failed: {exc}") from exc


@router.post("/reset", status_code=204)
def reset_temporal_engine() -> None:
    """Reset the current process-local temporal engine."""
    temporal_engine.reset()
