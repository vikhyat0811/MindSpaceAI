from dataclasses import dataclass
from typing import Optional

@dataclass
class WindowPrediction:
    window_index: int
    start_sample: int
    end_sample: int
    start_time: float
    end_time: float
    prediction: str
    class_id: int
    left_probability: float
    right_probability: float
    confidence: float

@dataclass
class IntentEvent:
    intent: str
    confidence: float
    source_window_index: int
    start_time: float
    end_time: float
    event_type: str
    transition_from: Optional[str] = None
