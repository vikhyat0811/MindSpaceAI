from pathlib import Path

import torch
from braindecode.models import EEGNeX


APP_DIR = Path(__file__).resolve().parents[1]
MODEL_PATH = APP_DIR / "models" / "eegnex_left_right_20ch.pt"

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


class EEGNeXModel:
    def __init__(self):
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"EEGNeX model not found at: {MODEL_PATH}"
            )

        self.device = DEVICE

        self.model = EEGNeX(
            n_chans=20,
            n_outputs=2,
            n_times=1000
        ).to(self.device)

        checkpoint = torch.load(
            MODEL_PATH,
            map_location=self.device,
            weights_only=False
        )

        if "model_state_dict" not in checkpoint:
            raise KeyError(
                "Checkpoint does not contain 'model_state_dict'."
            )

        self.model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        self.model.eval()
        self.metadata = checkpoint

        print("================================")
        print("EEGNeX MODEL LOADED")
        print("================================")
        print("Model path :", MODEL_PATH)
        print("Device     :", self.device)
        print("Channels   :", 20)
        print("Samples    :", 1000)
        print("Classes    :", "LEFT / RIGHT")
        print("================================")

    def predict_logits(self, tensor: torch.Tensor) -> torch.Tensor:
        tensor = tensor.to(self.device)

        with torch.no_grad():
            logits = self.model(tensor)

        return logits


eeg_model = EEGNeXModel()
