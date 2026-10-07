from pydantic import BaseModel, ConfigDict, Field

from .intent import IntentEventSchema


class AgentDecisionRequest(BaseModel):
    """Input supplied to Agentic AI.

    The agent receives validated intent plus the current environment
    context. It does not receive raw EEG for temporal validation.
    """

    model_config = ConfigDict(extra="forbid")

    intent_event: IntentEventSchema
    digital_twin_id: str | None = None
    user_id: str | None = None


class AgentDecisionResponse(BaseModel):
    """Agent's proposed decision before user confirmation."""

    model_config = ConfigDict(extra="forbid")

    decision_id: str
    intent: str = Field(
        ...,
        pattern=r"^(NO INTENT|LEFT|RIGHT)$",
    )

    suggested_action: str | None = None
    target_device_id: str | None = None
    target_device_name: str | None = None

    reasoning: str | None = None
    confidence: float = Field(
        ...,
        ge=0.0,
        le=1.0,
    )

    requires_confirmation: bool = True
