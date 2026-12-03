from pydantic import BaseModel, Field, ConfigDict
from .intent import IntentEventSchema
from .workflow import IntentWorkflowResult


class EEGWindowPredictionSchema(BaseModel):
    """One chronological model prediction for an overlapping EEG window."""

    model_config = ConfigDict(extra="forbid")

    window_index: int = Field(..., ge=0)
    start_sample: int = Field(..., ge=0)
    end_sample: int = Field(..., ge=1)
    start_time: float = Field(..., ge=0.0)
    end_time: float = Field(..., ge=0.0)
    prediction: str = Field(..., pattern=r"^(LEFT|RIGHT)$")
    class_id: int = Field(..., ge=0, le=1)
    left_probability: float = Field(..., ge=0.0, le=1.0)
    right_probability: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)


class EEGWindowRequest(BaseModel):
    """One model-sized EEG window.

    Runtime contract remains 20 channels x 1000 samples at 250 Hz.
    The caller must provide an active session belonging to the authenticated
    user so the prediction can be persisted safely.
    """

    model_config = ConfigDict(extra="forbid")

    eeg_data: list[list[float]] = Field(
        ...,
        description="EEG samples in [20][1000] channel-first format.",
    )
    sampling_rate: int = Field(default=250, description="Sampling frequency in Hz.")

    # Persistence always belongs to the authenticated user's active session.
    session_id: str = Field(..., min_length=1)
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


class EEGUploadResponse(BaseModel):
    """Result of parsing and processing one supported EEG recording."""

    model_config = ConfigDict(extra="forbid")

    prediction: str
    class_id: int = Field(..., ge=0, le=1)
    left_probability: float = Field(..., ge=0.0, le=1.0)
    right_probability: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    eeg_record_id: str
    analysis_result_id: str
    sample_count: int = Field(..., ge=1000)
    window_predictions: list[EEGWindowPredictionSchema]
    intent_sequence: list[str] = Field(..., description="Dominant LEFT/RIGHT prediction for each completed six-second signal block.")
    block_confidences: list[float] = Field(default_factory=list, description="Mean model confidence among windows voting for each six-second intent block.")
    intent_events: list[IntentEventSchema]
    workflow_result: IntentWorkflowResult
