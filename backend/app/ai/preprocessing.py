from pathlib import Path

import numpy as np
import torch


APP_DIR = Path(__file__).resolve().parents[1]
NORMALIZATION_PATH = APP_DIR / "models" / "normalization.npz"

EXPECTED_CHANNELS = [
    "Fz", "FC3", "FC1", "FCz", "FC2", "FC4",
    "C3", "C1", "Cz", "C2", "C4",
    "CP3", "CP1", "CPz", "CP2", "CP4",
    "P1", "Pz", "P2", "POz",
]

N_CHANNELS = 20
N_SAMPLES = 1000


def load_normalization():
    if not NORMALIZATION_PATH.exists():
        raise FileNotFoundError(
            f"Normalization file not found at: {NORMALIZATION_PATH}"
        )

    data = np.load(NORMALIZATION_PATH)

    train_mean = np.asarray(data["train_mean"], dtype=np.float32)
    train_std = np.asarray(data["train_std"], dtype=np.float32)

    if train_mean.size != N_CHANNELS:
        raise ValueError(
            f"Expected 20 normalization means, got {train_mean.size}"
        )

    if train_std.size != N_CHANNELS:
        raise ValueError(
            f"Expected 20 normalization std values, got {train_std.size}"
        )

    train_mean = train_mean.reshape(N_CHANNELS, 1)
    train_std = train_std.reshape(N_CHANNELS, 1)
    train_std = np.maximum(train_std, 1e-8)

    return train_mean, train_std


TRAIN_MEAN, TRAIN_STD = load_normalization()


def preprocess_eeg_window(eeg_window):
    eeg_window = np.asarray(eeg_window, dtype=np.float32)

    if eeg_window.shape != (N_CHANNELS, N_SAMPLES):
        raise ValueError(
            f"Expected EEG shape (20, 1000), got {eeg_window.shape}"
        )

    normalized = (eeg_window - TRAIN_MEAN) / TRAIN_STD
    normalized = normalized.astype(np.float32)

    return torch.from_numpy(normalized).unsqueeze(0)
