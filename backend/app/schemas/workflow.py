from typing import Literal

from pydantic import BaseModel, ConfigDict
from pydantic import Field


class IntentWorkflowResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal[
        "NO_BLOCKS",
        "AWAITING_DEVICE_SELECTION",
        "AWAITING_DEVICE_SELECTION",
        "DEVICE_SELECTED",
        "DEVICE_DESELECTED",
        "ACTION_PENDING_CONFIRMATION",
        "NO_ACTION",
        "CLARIFY",
        "REJECT",
    ]
    message: str
    device_id: str | None = None
    device_name: str | None = None
    action_id: str | None = None
    action_type: str | None = None
    action_value: int | None = None
    property_name: str | None = None
    property_value: str | None = None
    decision_id: str | None = None
    decision_outcome: str | None = None
    reason_code: str | None = None
    twin_version: int | None = None
    confirmation_required: bool | None = None
    intent_sequence: list[str] = Field(default_factory=list)
    block_confidences: list[float] = Field(default_factory=list)


class SequenceActionConfirmationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action_id: str
    session_id: str
    confirmed: bool = False
    room_id: str = "room_default"


class SequenceActionExecutionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool
    action_id: str
    device_id: str
    action_type: str
    message: str
    new_state: str | None = None
