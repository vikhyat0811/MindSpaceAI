"""Typed inputs and outputs for the context-aware proposal layer.

These contracts are not wired into API execution. They describe a bounded
decision context and a proposal that must be validated by server policy.
"""

from math import isfinite
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


IntentLabel = Literal["LEFT", "RIGHT"]
DecisionOutcome = Literal[
    "PROPOSE_SELECTION",
    "PROPOSE_DESELECTION",
    "PROPOSE_ACTION",
    "NO_ACTION",
    "CLARIFY",
    "REJECT",
]


class DecisionDeviceContext(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=120)
    device_type: str = Field(..., min_length=1, max_length=80)
    state: Literal["ON", "OFF"]
    available_actions: list[str] = Field(default_factory=list, max_length=32)
    properties: dict[str, str | int | float | bool] = Field(default_factory=dict)
    property_options: dict[str, list[str]] = Field(default_factory=dict, max_length=32)


class RecentActionContext(BaseModel):
    """Minimal recent action metadata; never includes raw EEG or secrets."""

    model_config = ConfigDict(extra="forbid")

    action_type: str = Field(..., min_length=1, max_length=40)
    device_id: str = Field(..., min_length=1, max_length=100)
    status: Literal["success", "rejected", "failed"]
    occurred_at: str = Field(..., min_length=1, max_length=40)


class AgentDecisionContext(BaseModel):
    """One authenticated, room-scoped snapshot for a pure proposal decision."""

    model_config = ConfigDict(extra="forbid")

    room_id: str = Field(..., min_length=1, max_length=100)
    twin_version: int = Field(..., ge=1)
    intent_sequence: list[IntentLabel] = Field(default_factory=list, max_length=120)
    # Mean confidence of the windows supporting each six-second block label.
    # None means the caller cannot provide validated block-level confidence.
    block_confidences: list[float] | None = None
    selected_device_id: str | None = Field(default=None, max_length=100)
    devices: dict[str, DecisionDeviceContext] = Field(default_factory=dict, max_length=500)
    device_selection: dict[str, str] = Field(default_factory=dict, max_length=500)
    device_actions: dict[str, dict[str, str]] = Field(default_factory=dict, max_length=500)
    remove_sequence: str | None = Field(default=None, max_length=500)
    has_pending_action: bool = False
    recent_actions: list[RecentActionContext] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_confidence_alignment(self):
        if self.block_confidences is not None:
            if len(self.block_confidences) != len(self.intent_sequence):
                raise ValueError("block_confidences must align with intent_sequence.")
            if any(not isfinite(confidence) or not 0.0 <= confidence <= 1.0 for confidence in self.block_confidences):
                raise ValueError("Every block confidence must be between 0 and 1.")
        return self


class AgentDecisionProposal(BaseModel):
    """A proposal only; execution is exclusively handled by server code."""

    model_config = ConfigDict(extra="forbid")

    decision_id: str = Field(..., min_length=1, max_length=64)
    room_id: str = Field(..., min_length=1, max_length=100)
    twin_version: int = Field(..., ge=1)
    intent_sequence: list[IntentLabel] = Field(default_factory=list, max_length=120)
    outcome: DecisionOutcome
    device_id: str | None = Field(default=None, max_length=100)
    device_name: str | None = Field(default=None, max_length=120)
    action: Literal["TURN_ON", "TURN_OFF", "SET_SPEED", "SET_PROPERTY"] | None = None
    value: int | None = Field(default=None, ge=1, le=3)
    property_name: str | None = Field(default=None, max_length=40)
    property_value: str | None = Field(default=None, max_length=40)
    confirmation_required: bool
    reason_code: str = Field(..., min_length=1, max_length=64)
    explanation: str = Field(..., min_length=1, max_length=240)

    @model_validator(mode="after")
    def validate_outcome_fields(self):
        if self.outcome == "PROPOSE_ACTION":
            if self.device_id is None or self.action is None or not self.confirmation_required:
                raise ValueError("Action proposals require a target, an action, and confirmation.")
            if self.action == "SET_SPEED" and self.value is None:
                raise ValueError("SET_SPEED proposals require a speed value.")
            if self.action == "SET_PROPERTY" and (self.property_name is None or self.property_value is None):
                raise ValueError("SET_PROPERTY proposals require a setting name and value.")
        if self.outcome in {"PROPOSE_SELECTION", "PROPOSE_DESELECTION"}:
            if self.device_id is None or self.action is not None or self.confirmation_required:
                raise ValueError("Selection proposals require a target and cannot execute a device action.")
        if self.outcome in {"NO_ACTION", "CLARIFY", "REJECT"} and self.action is not None:
            raise ValueError("Non-action decisions cannot include an executable action.")
        if self.action != "SET_SPEED" and self.value is not None:
            raise ValueError("Only SET_SPEED proposals may contain an action value.")
        if self.action != "SET_PROPERTY" and (self.property_name is not None or self.property_value is not None):
            raise ValueError("Only SET_PROPERTY proposals may contain a setting name and value.")
        return self
