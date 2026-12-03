from dataclasses import dataclass

@dataclass
class TemporalEngineConfig:
    sample_rate: int = 250
    window_samples: int = 1000
    step_samples: int = 500
    intent_block_samples: int = 1500
    confidence_threshold: float = 0.65
    confirmation_windows: int = 3
    smoothing_window: int = 3
    cooldown_windows: int = 2
    idle_windows: int = 3

    def __post_init__(self):
        if self.sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        if self.window_samples <= 0:
            raise ValueError("window_samples must be positive")
        if self.step_samples <= 0 or self.step_samples > self.window_samples:
            raise ValueError("step_samples must be between 1 and window_samples")
        if self.intent_block_samples <= 0:
            raise ValueError("intent_block_samples must be positive")
        if not 0.0 <= self.confidence_threshold <= 1.0:
            raise ValueError("confidence_threshold must be between 0 and 1")
        if self.confirmation_windows <= 0:
            raise ValueError("confirmation_windows must be positive")
        if self.smoothing_window <= 0:
            raise ValueError("smoothing_window must be positive")
        if self.cooldown_windows < 0:
            raise ValueError("cooldown_windows cannot be negative")
        if self.idle_windows <= 0:
            raise ValueError("idle_windows must be positive")
