from enum import Enum
from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


class ActionType(str, Enum):
    TURN_ON = "TURN_ON"
    TURN_OFF = "TURN_OFF"
    SET_STATE = "SET_STATE"


class ActionRequest(BaseModel):
    """Action requested after an agent decision and user confirmation."""

    model_config = ConfigDict(extra="forbid")

    action_id: str | None = None
    action_type: ActionType

    device_id: str
    device_name: str | None = None

    parameters: dict[str, str | int | float | bool] = Field(
        default_factory=dict
    )

    confirmed: bool = False
    intent_event_id: str = Field(..., min_length=1)
    session_id: str = Field(..., min_length=1)
    room_id: str = Field(default="room_default", min_length=1, max_length=100)


class ActionResponse(BaseModel):
    """Result of an attempted action execution."""

    model_config = ConfigDict(extra="forbid")

    action_id: str
    success: bool

    device_id: str
    action_type: ActionType

    message: str
    new_state: str | None = None

    executed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
