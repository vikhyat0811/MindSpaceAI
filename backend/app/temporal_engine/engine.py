import numpy as np

from .config import TemporalEngineConfig
from .models import TemporalBatchResult, IntentBlockPrediction
from .windowing import EEGWindowBuffer
from .smoother import PredictionSmoother
from .state_machine import IntentStateMachine

class TemporalEngine:
    def __init__(self, config=None):
        self.config = config or TemporalEngineConfig()
        self.window_buffer = EEGWindowBuffer(self.config)
        self.smoother = PredictionSmoother(self.config.smoothing_window)
        self.intent_block_votes = {}
        self.next_intent_block = 0
        self.completed_intent_sequence = []
        self.completed_intent_blocks = []
        self.state_machine = IntentStateMachine(
            confirmation_windows=self.config.confirmation_windows,
            cooldown_windows=self.config.cooldown_windows,
            idle_windows=self.config.idle_windows,
        )

    def reset(self):
        self.window_buffer.reset()
        self.smoother.reset()
        self.state_machine.reset()
        self.intent_block_votes.clear()
        self.next_intent_block = 0
        self.completed_intent_sequence.clear()
        self.completed_intent_blocks.clear()

    def push(self, eeg_chunk):
        return self.push_with_predictions(eeg_chunk).events

    def push_with_predictions(self, eeg_chunk, end_of_stream: bool = False) -> TemporalBatchResult:
        eeg_chunk = np.asarray(eeg_chunk, dtype=np.float32)

        if eeg_chunk.ndim != 2 or eeg_chunk.shape[0] != 20:
            raise ValueError("EEG chunk must have shape (20, N)")

        window_predictions = self.window_buffer.push(eeg_chunk)
        events = []
        intent_sequence = []
        intent_blocks = []

        for wp in window_predictions:
            window_center = (wp.start_sample + wp.end_sample) // 2
            block_index = window_center // self.config.intent_block_samples
            votes = self.intent_block_votes.setdefault(block_index, [])
            votes.append(wp)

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

        received_through = self.window_buffer.buffer_start_sample + self.window_buffer.buffer.shape[1]
        completed_through = received_through // self.config.intent_block_samples
        if end_of_stream and received_through % self.config.intent_block_samples:
            completed_through += 1

        while self.next_intent_block < completed_through:
            votes = self.intent_block_votes.pop(self.next_intent_block, [])
            if votes:
                counts = {"LEFT": 0, "RIGHT": 0}
                confidence_totals = {"LEFT": 0.0, "RIGHT": 0.0}
                for prediction in votes:
                    counts[prediction.prediction] += 1
                    confidence_totals[prediction.prediction] += prediction.confidence
                dominant = max(
                    ("LEFT", "RIGHT"),
                    key=lambda label: (
                        counts[label],
                        confidence_totals[label],
                        votes[-1].prediction == label,
                    ),
                )
                intent_sequence.append(dominant)
                self.completed_intent_sequence.append(dominant)
                winning = [item for item in votes if item.prediction == dominant]
                block = IntentBlockPrediction(
                    block_index=self.next_intent_block,
                    prediction=dominant,
                    confidence=float(sum(item.confidence for item in winning) / len(winning)),
                    winning_windows=len(winning),
                    total_windows=len(votes),
                )
                intent_blocks.append(block)
                self.completed_intent_blocks.append(block)
            self.next_intent_block += 1

        return TemporalBatchResult(
            window_predictions=window_predictions,
            intent_sequence=intent_sequence,
            complete_intent_sequence=list(self.completed_intent_sequence),
            events=events,
            intent_blocks=intent_blocks,
        )
