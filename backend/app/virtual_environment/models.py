from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple


@dataclass
class VirtualObject:
    object_id: str
    name: str
    object_type: str
    position: Optional[Tuple[float, float]] = None
    state: Optional[str] = None
    properties: Dict[str, object] = field(default_factory=dict)
    property_options: Dict[str, List[str]] = field(default_factory=dict)
    property_labels: Dict[str, str] = field(default_factory=dict)
    available_actions: List[str] = field(default_factory=list)


@dataclass
class VirtualUser:
    position: Optional[Tuple[float, float]] = None
    orientation: Optional[str] = None


@dataclass
class VirtualEnvironmentState:
    environment_id: str
    name: str
    user: VirtualUser
    objects: Dict[str, VirtualObject] = field(default_factory=dict)
    last_execution: Optional[dict] = None
    selected_device_id: Optional[str] = None
