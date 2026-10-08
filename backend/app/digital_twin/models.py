from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class DeviceState:
    device_id: str
    name: str
    device_type: str
    state: str = "OFF"
    speed: Optional[int] = None
    position: Optional[Tuple[float, float]] = None
    available_actions: List[str] = field(default_factory=list)


@dataclass
class EnvironmentState:
    environment_id: str
    name: str
    user_position: Optional[Tuple[float, float]] = None
    user_orientation: Optional[str] = None
    devices: Dict[str, DeviceState] = field(default_factory=dict)
    detected_objects: List[dict] = field(default_factory=list)


@dataclass
class DigitalTwinState:
    environment: EnvironmentState
    version: int = 1
    last_updated: Optional[str] = None
