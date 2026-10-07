from collections import deque

class PredictionSmoother:
    def __init__(self, window_size: int = 3):
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        self.window_size = window_size
        self.history = deque(maxlen=window_size)

    def reset(self):
        self.history.clear()

    def add(self, prediction: str) -> str:
        if prediction not in {"LEFT", "RIGHT"}:
            raise ValueError("prediction must be LEFT or RIGHT")

        self.history.append(prediction)
        left = sum(p == "LEFT" for p in self.history)
        right = sum(p == "RIGHT" for p in self.history)

        if left > right:
            return "LEFT"
        if right > left:
            return "RIGHT"
        return prediction
