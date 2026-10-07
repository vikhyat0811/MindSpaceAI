from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


class IntentEventSchema(BaseModel):
    """Validated intent emitted by the Temporal Engine.

    Semantic values are intentionally limited to:
    NO INTENT, LEFT, RIGHT.

    A transition is represented through metadata rather than a new
    neural-network class.
    """

    model_config = ConfigDict(extra="forbid")

    event_id: str | None = None
    session_id: str | None = None

    intent: str = Field(
        ...,
        pattern=r"^(NO INTENT|LEFT|RIGHT)$",
    )

    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
    )

    source_window_index: int = Field(
        ...,
        ge=0,
    )

    start_time: float = Field(
        ...,
        ge=0.0,
    )

    end_time: float = Field(
        ...,
        ge=0.0,
    )

    event_type: str = Field(
        ...,
        pattern=r"^(INTENT_CONFIRMED|INTENT_TRANSITION|INTENT_CLEARED)$",
    )

    transition_from: str | None = Field(
        default=None,
        pattern=r"^(LEFT|RIGHT)$",
    )

    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
