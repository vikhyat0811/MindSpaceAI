import numpy as np

from .config import TemporalEngineConfig
from .smoother import PredictionSmoother

def test_smoother_majority_vote():
    smoother = PredictionSmoother(3)
    assert smoother.add("LEFT") == "LEFT"
    assert smoother.add("LEFT") == "LEFT"
    assert smoother.add("RIGHT") == "LEFT"

def test_config_defaults():
    config = TemporalEngineConfig()
    assert config.sample_rate == 250
    assert config.window_samples == 1000
    assert config.step_samples == 500
    assert config.confidence_threshold == 0.65
    assert config.confirmation_windows == 3
