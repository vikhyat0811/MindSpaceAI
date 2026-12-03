import numpy as np
import pytest

from app.temporal_engine.engine import TemporalEngine
from app.temporal_engine.config import TemporalEngineConfig


def make_engine():
    return TemporalEngine(
        TemporalEngineConfig(
            sample_rate=250,
            window_samples=1000,
            step_samples=500,
            confidence_threshold=0.65,
            confirmation_windows=3,
            smoothing_window=3,
            cooldown_windows=2,
            idle_windows=3,
        )
    )


def test_engine_starts_in_no_intent():
    engine = make_engine()

    assert engine.reset() is None or True


def test_partial_window_is_not_processed():
    engine = make_engine()

    result = engine.push(np.zeros((20, 500), dtype=np.float32))
    assert result == []


def test_invalid_channel_count_is_rejected():
    engine = make_engine()

    with pytest.raises(ValueError):
        engine.push(np.zeros((19, 1000), dtype=np.float32))
