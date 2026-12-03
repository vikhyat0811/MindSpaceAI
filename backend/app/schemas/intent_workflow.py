from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


IntentSequence = Annotated[
    str,
    Field(pattern=r"^(LEFT|RIGHT)(\+(LEFT|RIGHT))*$"),
]


class IntentWorkflowMapping(BaseModel):
    """User-owned intent patterns for device selection and device tasks."""

    model_config = ConfigDict(extra="forbid")

    device_selection: dict[IntentSequence, str] = Field(default_factory=dict)
    device_actions: dict[str, dict[str, IntentSequence]] = Field(default_factory=dict)
    remove_sequence: IntentSequence = "RIGHT+RIGHT"
    auto_mapped: bool = False
