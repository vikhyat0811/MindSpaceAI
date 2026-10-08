from copy import deepcopy
from typing import Optional

from .models import VirtualEnvironmentState, VirtualObject, VirtualUser


class VirtualEnvironment:
    """Software-side execution representation of Part 04.

    This module is intentionally independent from the Android renderer.
    It keeps a machine-readable simulated world and applies only supported
    actions. The Digital Twin remains the authoritative structured state
    representation and can be synchronized after confirmed execution.
    """

    def __init__(self, environment_id: str = "env-001", name: str = "MindSpaceAI Demo Room"):
        self._state = VirtualEnvironmentState(
            environment_id=environment_id,
            name=name,
            user=VirtualUser(),
            objects={
                "lamp_01": VirtualObject(
                    object_id="lamp_01",
                    name="Lamp",
                    object_type="lamp",
                    position=(3.0, 4.0),
                    state="OFF",
                    available_actions=["TURN_ON", "TURN_OFF"],
                ),
                "fan_01": VirtualObject(
                    object_id="fan_01",
                    name="Fan",
                    object_type="fan",
                    position=(4.1, 3.0),
                    state="OFF",
                    properties={"speed": 1},
                    available_actions=["TURN_ON", "TURN_OFF", "SET_SPEED"],
                ),
                "tv_01": VirtualObject(
                    object_id="tv_01",
                    name="TV",
                    object_type="tv",
                    position=None,
                    state="OFF",
                    available_actions=["TURN_ON", "TURN_OFF"],
                ),
            },
        )

    def get_state(self) -> VirtualEnvironmentState:
        return deepcopy(self._state)

    def get_object(self, object_id: str) -> Optional[VirtualObject]:
        obj = self._state.objects.get(object_id)
        return deepcopy(obj) if obj else None

    def execute(
        self,
        action: str,
        target: str,
        value=None,
    ) -> dict:
        obj = self._state.objects.get(target)

        if obj is None:
            return self._failure(action, target, "Unknown virtual object.")

        if action not in obj.available_actions:
            return self._failure(action, target, "Action is not supported by this object.")

        if action == "TURN_ON":
            obj.state = "ON"

        elif action == "TURN_OFF":
            obj.state = "OFF"

        elif action == "SET_SPEED":
            if obj.object_type != "fan" or not isinstance(value, int) or not 1 <= value <= 3:
                return self._failure(action, target, "Invalid fan speed.")
            obj.state = "ON"
            obj.properties["speed"] = value

        else:
            return self._failure(action, target, "Unsupported action.")

        result = {
            "success": True,
            "action": action,
            "target": target,
            "message": "Virtual action executed successfully.",
            "object_state": self._serialize_object(obj),
        }
        self._state.last_execution = result
        return result

    def _failure(self, action: str, target: str, message: str) -> dict:
        return {
            "success": False,
            "action": action,
            "target": target,
            "message": message,
        }

    @staticmethod
    def _serialize_object(obj: VirtualObject) -> dict:
        return {
            "object_id": obj.object_id,
            "name": obj.name,
            "object_type": obj.object_type,
            "position": obj.position,
            "state": obj.state,
            "properties": dict(obj.properties),
        }
