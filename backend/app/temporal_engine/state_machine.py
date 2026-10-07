from typing import Optional
from .models import IntentEvent

class IntentStateMachine:
    def __init__(
        self,
        confirmation_windows: int = 3,
        cooldown_windows: int = 2,
        idle_windows: int = 3,
    ):
        self.confirmation_windows = confirmation_windows
        self.cooldown_windows = cooldown_windows
        self.idle_windows = idle_windows
        self.reset()

    def reset(self):
        self.confirmed_state = "NO INTENT"
        self.candidate_state: Optional[str] = None
        self.candidate_count = 0
        self.idle_count = 0
        self.cooldown_remaining = 0

    def update(self, prediction, confidence, source_window_index, start_time, end_time):
        if confidence < 0.65:
            return self._handle_idle(
                confidence, source_window_index, start_time, end_time
            )

        if self.cooldown_remaining > 0:
            self.cooldown_remaining -= 1
            return None

        if prediction not in {"LEFT", "RIGHT"}:
            return self._handle_idle(
                confidence, source_window_index, start_time, end_time
            )

        self.idle_count = 0

        if prediction == self.candidate_state:
            self.candidate_count += 1
        else:
            self.candidate_state = prediction
            self.candidate_count = 1

        if self.candidate_count < self.confirmation_windows:
            return None

        if self.confirmed_state == prediction:
            return None

        previous = self.confirmed_state
        self.confirmed_state = prediction
        self.candidate_state = None
        self.candidate_count = 0
        self.cooldown_remaining = self.cooldown_windows

        event_type = (
            "INTENT_CONFIRMED"
            if previous == "NO INTENT"
            else "INTENT_TRANSITION"
        )

        return IntentEvent(
            intent=prediction,
            confidence=confidence,
            source_window_index=source_window_index,
            start_time=start_time,
            end_time=end_time,
            event_type=event_type,
            transition_from=None if previous == "NO INTENT" else previous,
        )

    def _handle_idle(self, confidence, source_window_index, start_time, end_time):
        self.candidate_state = None
        self.candidate_count = 0
        self.idle_count += 1

        if (
            self.confirmed_state != "NO INTENT"
            and self.idle_count >= self.idle_windows
        ):
            previous = self.confirmed_state
            self.confirmed_state = "NO INTENT"
            self.idle_count = 0
            return IntentEvent(
                intent="NO INTENT",
                confidence=confidence,
                source_window_index=source_window_index,
                start_time=start_time,
                end_time=end_time,
                event_type="INTENT_CLEARED",
                transition_from=previous,
            )

        return None
