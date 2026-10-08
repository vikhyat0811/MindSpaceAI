from pydantic import BaseModel, Field, ConfigDict


class EEGWindowRequest(BaseModel):
    """One model-sized EEG window.

    Runtime contract remains 20 channels x 1000 samples at 250 Hz.
    Optional database context enables persistence without changing the
    existing inference contract for callers that do not yet use sessions.
    """

    model_config = ConfigDict(extra="forbid")

    eeg_data: list[list[float]] = Field(
        ...,
        description="EEG samples in [20][1000] channel-first format.",
    )
    sampling_rate: int = Field(default=250, description="Sampling frequency in Hz.")

    # Optional MongoDB context. Existing callers can omit these fields.
    user_id: str | None = None
    session_id: str | None = None
    file_name: str | None = None

    def validate_shape(self) -> None:
        if len(self.eeg_data) != 20:
            raise ValueError(f"Expected 20 channels, got {len(self.eeg_data)}.")
        if any(len(channel) != 1000 for channel in self.eeg_data):
            raise ValueError("Every EEG channel must contain exactly 1000 samples.")
        if self.sampling_rate != 250:
            raise ValueError(f"Expected sampling rate 250 Hz, got {self.sampling_rate}.")


class EEGPredictionResponse(BaseModel):
    """Output of one EEGNeX model inference."""

    model_config = ConfigDict(extra="forbid")

    prediction: str
    class_id: int = Field(..., ge=0, le=1)
    left_probability: float = Field(..., ge=0.0, le=1.0)
    right_probability: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    eeg_record_id: str | None = None
    analysis_result_id: str | None = None
