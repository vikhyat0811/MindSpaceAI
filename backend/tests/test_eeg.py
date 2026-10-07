import numpy as np
import pytest

from app.ai.preprocessing import preprocess_eeg_window
from app.ai.inference import predict_eeg


EXPECTED_SHAPE = (20, 1000)


def test_preprocessing_accepts_valid_eeg_window():
    eeg = np.zeros(EXPECTED_SHAPE, dtype=np.float32)

    tensor = preprocess_eeg_window(eeg)

    assert tuple(tensor.shape) == (1, 20, 1000)
    assert tensor.dtype.is_floating_point


def test_preprocessing_rejects_wrong_shape():
    eeg = np.zeros((19, 1000), dtype=np.float32)

    with pytest.raises(ValueError):
        preprocess_eeg_window(eeg)


def test_inference_returns_binary_prediction_contract():
    eeg = np.zeros(EXPECTED_SHAPE, dtype=np.float32)

    result = predict_eeg(eeg)

    assert result["prediction"] in {"LEFT", "RIGHT"}
    assert result["class_id"] in {0, 1}
    assert 0.0 <= result["left_probability"] <= 1.0
    assert 0.0 <= result["right_probability"] <= 1.0
    assert 0.0 <= result["confidence"] <= 1.0
    assert abs(
        result["left_probability"] + result["right_probability"] - 1.0
    ) < 1e-5
