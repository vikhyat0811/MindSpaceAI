"""Pure conversion from one persisted room Twin to bounded agent context."""

from collections.abc import Mapping, Sequence
from math import isfinite

from app.schemas.agent_decision import (
    AgentDecisionContext,
    DecisionDeviceContext,
    RecentActionContext,
)


def build_decision_context(
    twin: Mapping,
    intent_sequence: Sequence[str],
    block_confidences: Sequence[float] | None = None,
    recent_actions: Sequence[Mapping] = (),
) -> AgentDecisionContext:
    """Build a validated snapshot without database access or side effects.

    The caller must load ``twin`` only after authenticating the user and
    verifying ownership of the requested room. This helper intentionally
    receives no user identity, credentials, raw EEG, or filesystem handles.
    """
    room_id = twin.get("roomId")
    version = twin.get("version")
    if not isinstance(room_id, str) or not room_id.strip():
        raise ValueError("Room context is missing a valid room ID.")
    if not isinstance(version, int) or isinstance(version, bool) or version < 1:
        raise ValueError("Room context is missing a valid Twin version.")

    devices = {}
    raw_devices = twin.get("objectStates") or {}
    if not isinstance(raw_devices, Mapping):
        raise ValueError("Room context contains an invalid device collection.")
    for device_id, saved in raw_devices.items():
        if not isinstance(device_id, str) or not isinstance(saved, Mapping):
            raise ValueError("Room context contains an invalid device record.")
        state = str(saved.get("state") or "").upper()
        if state not in {"ON", "OFF"}:
            raise ValueError(f"Device '{device_id}' has an invalid stored state.")
        raw_properties = {"speed": saved["speed"]} if saved.get("speed") is not None else {}
        saved_properties = saved.get("properties") or {}
        if not isinstance(saved_properties, Mapping):
            raise ValueError(f"Device '{device_id}' has invalid properties.")
        raw_properties.update(saved_properties)
        properties = {
            str(key): value
            for key, value in raw_properties.items()
            if isinstance(value, (str, int, float, bool))
            and (not isinstance(value, float) or isfinite(value))
        }
        actions = saved.get("availableActions") or saved.get("available_actions") or []
        if not isinstance(actions, Sequence) or isinstance(actions, (str, bytes)):
            raise ValueError(f"Device '{device_id}' has invalid available actions.")
        action_names = [str(action).upper() for action in actions]
        if saved.get("propertyOptions"):
            action_names.append("SET_PROPERTY")
        devices[device_id] = DecisionDeviceContext(
            name=str(saved.get("name") or device_id),
            device_type=str(saved.get("deviceType") or saved.get("device_type") or "unknown"),
            state=state,
            available_actions=action_names,
            properties=properties,
            property_options={
                str(key): [str(option) for option in values]
                for key, values in (saved.get("propertyOptions") or {}).items()
                if isinstance(values, Sequence) and not isinstance(values, (str, bytes))
            },
        )

    workflow = twin.get("intentWorkflow") or {}
    if not isinstance(workflow, Mapping):
        raise ValueError("Room context contains invalid intent mappings.")
    selection = workflow.get("device_selection") or {}
    actions = workflow.get("device_actions") or {}
    if not isinstance(selection, Mapping) or not isinstance(actions, Mapping):
        raise ValueError("Room context contains invalid intent mappings.")
    for device_mapping in actions.values():
        if not isinstance(device_mapping, Mapping):
            raise ValueError("Room context contains an invalid device-action mapping.")
    recent = [RecentActionContext.model_validate(item) for item in recent_actions[-20:]]
    pending = twin.get("pendingSequenceAction") or {}
    if not isinstance(pending, Mapping):
        raise ValueError("Room context contains an invalid pending action.")

    return AgentDecisionContext(
        room_id=room_id,
        twin_version=version,
        intent_sequence=list(intent_sequence),
        block_confidences=(list(block_confidences) if block_confidences is not None else None),
        selected_device_id=twin.get("selectedDeviceId"),
        devices=devices,
        device_selection={str(key): str(value) for key, value in selection.items()},
        device_actions={
            str(device_id): {str(action): str(pattern) for action, pattern in mapping.items()}
            for device_id, mapping in actions.items()
        },
        remove_sequence=workflow.get("remove_sequence"),
        has_pending_action=bool(pending.get("action_id")),
        recent_actions=recent,
    )
