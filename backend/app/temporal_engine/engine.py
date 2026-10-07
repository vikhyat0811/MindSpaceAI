import numpy as np

from .config import TemporalEngineConfig
from .windowing import EEGWindowBuffer
from .smoother import PredictionSmoother
from .state_machine import IntentStateMachine

class TemporalEngine:
    def __init__(self, config=None):
        self.config = config or TemporalEngineConfig()
        self.window_buffer = EEGWindowBuffer(self.config)
        self.smoother = PredictionSmoother(self.config.smoothing_window)
        self.state_machine = IntentStateMachine(
            confirmation_windows=self.config.confirmation_windows,
            cooldown_windows=self.config.cooldown_windows,
            idle_windows=self.config.idle_windows,
        )

    def reset(self):
        self.window_buffer.reset()
        self.smoother.reset()
        self.state_machine.reset()

    def push(self, eeg_chunk):
        eeg_chunk = np.asarray(eeg_chunk, dtype=np.float32)

        if eeg_chunk.ndim != 2 or eeg_chunk.shape[0] != 20:
            raise ValueError("EEG chunk must have shape (20, N)")

        window_predictions = self.window_buffer.push(eeg_chunk)
        events = []

        for wp in window_predictions:
            if wp.confidence >= self.config.confidence_threshold:
                smoothed = self.smoother.add(wp.prediction)
                event = self.state_machine.update(
                    prediction=smoothed,
                    confidence=wp.confidence,
                    source_window_index=wp.window_index,
                    start_time=wp.start_time,
                    end_time=wp.end_time,
                )
            else:
                event = self.state_machine.update(
                    prediction="NO INTENT",
                    confidence=wp.confidence,
                    source_window_index=wp.window_index,
                    start_time=wp.start_time,
                    end_time=wp.end_time,
                )

            if event is not None:
                events.append(event)

        return events
