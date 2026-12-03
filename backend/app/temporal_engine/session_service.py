"""In-process temporal engines isolated by authenticated user and session."""

from dataclasses import dataclass
from threading import RLock
from uuid import uuid4

import numpy as np

from app.database.repositories.analysis import create_analysis_result
from app.temporal_engine.engine import TemporalEngine
from app.temporal_engine.models import IntentEvent, WindowPrediction


@dataclass(frozen=True)
class PersistedIntentEvent:
    event_id: str
    event: IntentEvent


@dataclass
class _SessionEngine:
    engine: TemporalEngine
    lock: RLock


class SessionTemporalService:
    def __init__(self):
        self._engines: dict[tuple[str, str], _SessionEngine] = {}
        self._engines_lock = RLock()

    def process(
        self,
        user_id: str,
        session_id: str,
        eeg_data,
        eeg_record_id: str | None = None,
        sampling_rate: int = 250,
        end_of_stream: bool = False,
    ) -> tuple[list[WindowPrediction], list[str], list[str], list[PersistedIntentEvent], list[float]]:
        key = (user_id, session_id)
        with self._engines_lock:
            session_engine = self._engines.get(key)
            if session_engine is None:
                session_engine = _SessionEngine(TemporalEngine(), RLock())
                self._engines[key] = session_engine

        with session_engine.lock:
            batch = session_engine.engine.push_with_predictions(
                np.asarray(eeg_data, dtype=np.float32),
                end_of_stream=end_of_stream,
            )
            persisted_events = []
            for event in batch.events:
                event_id = str(uuid4())
                if eeg_record_id:
                    create_analysis_result(
                        user_id=user_id,
                        session_id=session_id,
                        eeg_record_id=eeg_record_id,
                        predicted_intention=event.intent,
                        confidence=event.confidence,
                        extracted_features={
                            "event_id": event_id,
                            "event_type": event.event_type,
                            "source_window_index": event.source_window_index,
                            "start_time": event.start_time,
                            "end_time": event.end_time,
                            "transition_from": event.transition_from,
                            "sampling_rate": sampling_rate,
                        },
                    )
                persisted_events.append(PersistedIntentEvent(event_id, event))
            return (
                batch.window_predictions,
                batch.intent_sequence,
                batch.complete_intent_sequence,
                persisted_events,
                [item.confidence for item in session_engine.engine.completed_intent_blocks],
            )

    def reset(self, user_id: str, session_id: str) -> None:
        with self._engines_lock:
            session_engine = self._engines.pop((user_id, session_id), None)
        if session_engine is not None:
            with session_engine.lock:
                session_engine.engine.reset()


session_temporal_service = SessionTemporalService()
