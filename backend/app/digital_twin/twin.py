from copy import deepcopy
from datetime import datetime, timezone
from typing import Optional

from .models import DigitalTwinState, EnvironmentState, DeviceState


class DigitalTwin:
    """In-memory structured representation of the current environment.

    The twin is deliberately independent from the visual/simulation layer and
    from MongoDB. Persistence can be added later without changing this API.
    """

    def __init__(self, environment: EnvironmentState):
        self._state = DigitalTwinState(
            environment=deepcopy(environment),
            version=1,
            last_updated=self._now(),
        )

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def get_state(self) -> DigitalTwinState:
        return deepcopy(self._state)

    def get_device(self, device_id: str) -> Optional[DeviceState]:
        device = self._state.environment.devices.get(device_id)
        return deepcopy(device) if device else None

    def apply_successful_device_state(
        self,
        device_id: str,
        state: str,
        speed: Optional[int] = None,
    ) -> DeviceState:
        device = self._state.environment.devices.get(device_id)
        if device is None:
            raise KeyError(f"Unknown device: {device_id}")

        device.state = state
        if speed is not None:
            device.speed = speed

        self._state.version += 1
        self._state.last_updated = self._now()
        return deepcopy(device)
