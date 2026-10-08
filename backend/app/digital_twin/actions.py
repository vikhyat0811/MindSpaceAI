from dataclasses import dataclass
from typing import Optional

from .twin import DigitalTwin


@dataclass
class ActionExecutionResult:
    success: bool
    action: str
    target: str
    message: str
    device_state: Optional[dict] = None


class DigitalTwinActionExecutor:
    """Execute only explicit, supported actions.

    The twin is updated only after the action has been validated and
    successfully applied. This is the software-only execution layer.
    """

    def __init__(self, twin: DigitalTwin):
        self.twin = twin

    def execute(self, action: str, target: str, speed: Optional[int] = None) -> ActionExecutionResult:
        device = self.twin.get_device(target)
        if device is None:
            return ActionExecutionResult(False, action, target, "Unknown device.")

        if action not in device.available_actions:
            return ActionExecutionResult(False, action, target, "Action is not supported by this device.")

        if action == "TURN_ON":
            updated = self.twin.apply_successful_device_state(target, "ON")
        elif action == "TURN_OFF":
            updated = self.twin.apply_successful_device_state(target, "OFF")
        elif action == "SET_SPEED":
            if device.device_type != "fan" or speed is None or not 1 <= speed <= 3:
                return ActionExecutionResult(False, action, target, "Invalid fan speed.")
            updated = self.twin.apply_successful_device_state(target, "ON", speed=speed)
        else:
            return ActionExecutionResult(False, action, target, "Unsupported action.")

        return ActionExecutionResult(
            True,
            action,
            target,
            "Action executed successfully.",
            {
                "device_id": updated.device_id,
                "name": updated.name,
                "type": updated.device_type,
                "state": updated.state,
                "speed": updated.speed,
            },
        )
