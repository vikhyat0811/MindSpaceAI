import torch

from app.ai.model import eeg_model
from app.ai.preprocessing import preprocess_eeg_window


CLASS_NAMES = {
    0: "LEFT",
    1: "RIGHT"
}


def predict_eeg(eeg_window):
    tensor = preprocess_eeg_window(eeg_window)

    logits = eeg_model.predict_logits(tensor)

    probabilities = torch.softmax(logits, dim=1)

    predicted_class = torch.argmax(
        probabilities,
        dim=1
    ).item()

    left_probability = probabilities[0, 0].item()
    right_probability = probabilities[0, 1].item()
    confidence = max(left_probability, right_probability)

    return {
        "prediction": CLASS_NAMES[predicted_class],
        "class_id": predicted_class,
        "left_probability": left_probability,
        "right_probability": right_probability,
        "confidence": confidence
    }
