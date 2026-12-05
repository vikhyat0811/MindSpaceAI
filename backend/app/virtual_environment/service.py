"""MongoDB-backed Virtual Environment simulator services.

The Digital Twin is the canonical persisted state. The Virtual Environment
hydrates an isolated simulator from that state for each request, executes an
approved action, then writes the result back with compare-and-set semantics.
"""

from datetime import datetime, timezone

from app.database.repositories.digital_twin import (
    get_or_create_digital_twin_for_user,
    update_device_state_for_user,
)
from app.database.repositories.logs import create_log

from .environment import VirtualEnvironment
from .executor import VirtualEnvironmentExecutor
from .models import VirtualObject


class VirtualEnvironmentService:
    """Execute software-only room actions against one user's Digital Twin."""

    def __init__(self, user_id: str, room_id: str | None = None):
        self.user_id = user_id
        self.room_id = room_id

    @staticmethod
    def _hydrate_environment(document: dict) -> VirtualEnvironment:
        environment = VirtualEnvironment()
        environment._state.environment_id = document.get("environmentId", environment._state.environment_id)
        environment._state.name = document.get("environmentName", environment._state.name)
        environment._state.selected_device_id = document.get("selectedDeviceId")
        environment._state.objects.clear()
        object_states = document.get("objectStates") or {}
        for object_id, saved in object_states.items():
            position = saved.get("position")
            properties = dict(saved.get("properties") or {})
            if saved.get("speed") is not None:
                properties.setdefault("speed", saved["speed"])
            property_options = dict(saved.get("propertyOptions") or {})
            property_labels = dict(saved.get("propertyLabels") or {})
            if saved.get("speed") is not None:
                property_options.setdefault("speed", ["1", "2", "3"])
                property_labels.setdefault("speed", "Speed")
                properties.setdefault("speed", saved["speed"])
            available_actions = list(saved.get("availableActions") or saved.get("available_actions") or [])
            if property_options and "SET_PROPERTY" not in available_actions:
                available_actions.append("SET_PROPERTY")
            environment._state.objects[object_id] = VirtualObject(
                object_id=object_id,
                name=saved.get("name") or object_id,
                object_type=str(saved.get("deviceType") or saved.get("device_type") or "unknown"),
                position=(float(position[0]), float(position[1]))
                if position is not None and len(position) == 2
                else None,
                state=str(saved.get("state") or "OFF").upper(),
                properties=properties,
                property_options={str(key): [str(value) for value in values] for key, values in property_options.items()},
                property_labels={str(key): str(value) for key, value in property_labels.items()},
                available_actions=available_actions,
            )
        return environment

    def get_state(self):
        document = self._load_twin()
        environment = self._hydrate_environment(document)
        environment._state.last_execution = document.get("lastExecution")
        return environment.get_state()

    def execute_action(
        self,
        action: str,
        target: str,
        session_id: str,
        trigger: str = "user_confirmed_virtual_environment_action",
        value=None,
        property_name: str | None = None,
        property_value: str | None = None,
    ) -> dict:
        document = self._load_twin()
        object_states = document.get("objectStates") or {}
        saved = object_states.get(target)
        if saved is None:
            raise KeyError("Unknown virtual object.")

        previous_state = str(saved.get("state") or "").upper()
        allowed_actions = {
            str(item).upper()
            for item in (saved.get("availableActions") or saved.get("available_actions") or [])
        }
        device_type = str(saved.get("deviceType") or saved.get("device_type") or "").lower()
        if saved.get("propertyOptions") or (saved.get("speed") is not None and device_type == "fan"):
            allowed_actions.add("SET_PROPERTY")
        desired_state = {"TURN_ON": "ON", "TURN_OFF": "OFF", "SET_SPEED": "ON", "SET_PROPERTY": previous_state}.get(action)
        if desired_state is None:
            raise ValueError("Unsupported virtual device action.")
        if previous_state not in {"ON", "OFF"}:
            raise ValueError("Stored virtual object state is invalid.")
        if action not in allowed_actions:
            raise ValueError("Action is not supported by this stored virtual object.")
        if action == "SET_SPEED" and (device_type != "fan" or not isinstance(value, int) or not 1 <= value <= 3):
            raise ValueError("Fan speed must be an integer from 1 to 3.")
        if action not in {"SET_SPEED", "SET_PROPERTY"} and previous_state == desired_state:
            raise ValueError(f"Object is already in state '{desired_state}'.")

        if action == "SET_PROPERTY":
            properties = saved.get("properties") or {}
            property_options = dict(saved.get("propertyOptions") or {})
            if device_type == "fan" and saved.get("speed") is not None:
                property_options.setdefault("speed", ["1", "2", "3"])
            if not isinstance(property_name, str) or property_name not in property_options:
                raise ValueError("This device does not have that configurable setting.")
            if not isinstance(property_value, str) or property_value not in property_options[property_name]:
                raise ValueError("The selected value is not supported for this device setting.")
            current_value = properties.get(property_name, saved.get("speed") if property_name == "speed" else None)
            if str(current_value) == property_value:
                raise ValueError("This device setting already has that value.")

        environment = self._hydrate_environment(document)
        virtual_object = environment._state.objects.get(target)
        if virtual_object is None or virtual_object.object_type.lower() != device_type:
            raise ValueError("Stored virtual object is incompatible with the simulator.")
        result = VirtualEnvironmentExecutor(environment).execute(
            action, target, value=value, property_name=property_name, property_value=property_value
        )
        if not result.get("success"):
            raise ValueError(result.get("message") or "Virtual action was rejected.")

        object_state = result.get("object_state") or {}
        new_state = str(object_state.get("state") or "").upper()
        if action != "SET_PROPERTY" and new_state != desired_state:
            raise RuntimeError("Virtual executor returned an unexpected state.")

        executed_at = datetime.now(timezone.utc)
        last_execution = {
            **result,
            "session_id": session_id,
            "trigger": trigger,
            "executed_at": executed_at,
        }
        persistence_args = dict(
            user_id=self.user_id,
            device_id=target,
            state=new_state,
            expected_state=previous_state,
            speed=(object_state.get("properties") or {}).get("speed"),
            properties=(object_state.get("properties") if action in {"SET_PROPERTY", "SET_SPEED"} else None),
            last_execution=last_execution,
            expected_version=document.get("version"),
        )
        if self.room_id not in (None, "room_default"):
            persistence_args["room_id"] = self.room_id
        updated = update_device_state_for_user(**persistence_args)
        if not updated:
            raise RuntimeError("Virtual object changed during action; reload and retry.")

        create_log(
            user_id=self.user_id,
            session_id=session_id,
            action_type=action,
            device_name=saved.get("name") or target,
            trigger=trigger,
            status="success",
            details={
                "target": target,
                "previous_state": previous_state,
                "new_state": new_state,
                "properties": object_state.get("properties") or {},
                "message": result.get("message"),
            },
        )
        return last_execution

    def _load_twin(self):
        if self.room_id in (None, "room_default"):
            return get_or_create_digital_twin_for_user(self.user_id)
        return get_or_create_digital_twin_for_user(self.user_id, self.room_id)


def get_virtual_environment_service(user_id: str, room_id: str | None = None) -> VirtualEnvironmentService:
    """Create a request-local service; MongoDB holds the authoritative state."""
    return VirtualEnvironmentService(user_id, room_id)
