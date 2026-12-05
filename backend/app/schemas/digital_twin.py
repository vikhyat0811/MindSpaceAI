from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class DeviceState(BaseModel):
    model_config = ConfigDict(extra="allow")

    device_id: str
    name: str
    device_type: str
    state: str
    properties: dict[str, Any] = Field(default_factory=dict)
    property_options: dict[str, list[str]] = Field(default_factory=dict)
    property_labels: dict[str, str] = Field(default_factory=dict)


class EnvironmentState(BaseModel):
    model_config = ConfigDict(extra="allow")

    environment_id: str
    name: str = "Room"
    devices: list[DeviceState] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class DigitalTwinState(BaseModel):
    model_config = ConfigDict(extra="allow")

    twin_id: str
    user_id: str | None = None
    room_id: str = "room_default"
    environment: EnvironmentState
    version: int = Field(default=1, ge=1)
