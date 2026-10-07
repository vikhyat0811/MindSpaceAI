import numpy as np

from app.ai.inference import predict_eeg
from .models import WindowPrediction

class EEGWindowBuffer:
    def __init__(self, config):
        self.config = config
        self.buffer = np.empty((20, 0), dtype=np.float32)
        self.buffer_start_sample = 0
        self.next_window_start = 0
        self.window_index = 0

    def reset(self):
        self.buffer = np.empty((20, 0), dtype=np.float32)
        self.buffer_start_sample = 0
        self.next_window_start = 0
        self.window_index = 0

    def push(self, eeg_chunk):
        eeg_chunk = np.asarray(eeg_chunk, dtype=np.float32)

        if eeg_chunk.ndim != 2 or eeg_chunk.shape[0] != 20:
            raise ValueError("EEG chunk must have shape (20, N)")
        if eeg_chunk.shape[1] == 0:
            return []

        self.buffer = np.concatenate([self.buffer, eeg_chunk], axis=1)
        results = []

        while self.next_window_start + self.config.window_samples <= (
            self.buffer_start_sample + self.buffer.shape[1]
        ):
            local_start = self.next_window_start - self.buffer_start_sample
            local_end = local_start + self.config.window_samples
            window = self.buffer[:, local_start:local_end]

            result = predict_eeg(window)

            start_sample = self.next_window_start
            end_sample = start_sample + self.config.window_samples

            results.append(
                WindowPrediction(
                    window_index=self.window_index,
                    start_sample=start_sample,
                    end_sample=end_sample,
                    start_time=start_sample / self.config.sample_rate,
                    end_time=end_sample / self.config.sample_rate,
                    prediction=result["prediction"],
                    class_id=result["class_id"],
                    left_probability=result["left_probability"],
                    right_probability=result["right_probability"],
                    confidence=result["confidence"],
                )
            )

            self.window_index += 1
            self.next_window_start += self.config.step_samples

        keep_from = self.next_window_start
        local_keep = max(0, keep_from - self.buffer_start_sample)

        if local_keep > 0:
            self.buffer = self.buffer[:, local_keep:]
            self.buffer_start_sample += local_keep

        return results
