"""Deterministic selection/task workflow driven by six-second intent blocks."""

from uuid import uuid4

from app.database.repositories.digital_twin import (
    get_or_create_digital_twin_for_user,
    clear_pending_sequence_action,
    save_pending_sequence_action,
    set_selected_device_for_user,
)


def process_intent_sequence(user_id: str, session_id: str, sequence: list[str], room_id: str | None = None) -> dict:
    if not sequence:
        return {"status": "NO_BLOCKS", "message": "No complete intent blocks were available."}

    twin = (
        get_or_create_digital_twin_for_user(user_id)
        if room_id in (None, "room_default")
        else get_or_create_digital_twin_for_user(user_id, room_id)
    )
    room_id = twin.get("roomId", room_id or "room_default")
    mapping = twin.get("intentWorkflow") or {}
    selection_mappings = mapping.get("device_selection") or {}
    action_mappings = mapping.get("device_actions") or {}
    sequence_key = "+".join(sequence)
    devices = twin.get("objectStates") or {}
    selected_device_id = twin.get("selectedDeviceId")
    existing_pending = twin.get("pendingSequenceAction") or {}
    if existing_pending.get("action_id"):
        if room_id == "room_default":
            clear_pending_sequence_action(user_id, existing_pending["action_id"])
        else:
            clear_pending_sequence_action(user_id, existing_pending["action_id"], room_id)

    if selected_device_id not in devices:
        selected_device_id = None
        if twin.get("selectedDeviceId"):
            if room_id == "room_default":
                set_selected_device_for_user(user_id, None)
            else:
                set_selected_device_for_user(user_id, None, room_id)

    if selected_device_id is None:
        device_id = selection_mappings.get(sequence_key)
        if device_id not in devices:
            return {
                "status": "AWAITING_DEVICE_SELECTION",
                "message": "No configured device-selection sequence matched this recording.",
            }
        if room_id == "room_default":
            set_selected_device_for_user(user_id, device_id)
        else:
            set_selected_device_for_user(user_id, device_id, room_id)
        device = devices[device_id]
        return {
            "status": "DEVICE_SELECTED",
            "message": f"{device.get('name') or device_id} is now selected. Upload another EEG recording for a task or the remove sequence to deselect it.",
            "device_id": device_id,
            "device_name": device.get("name") or device_id,
        }

    if sequence_key == mapping.get("remove_sequence"):
        device = devices[selected_device_id]
        if room_id == "room_default":
            set_selected_device_for_user(user_id, None)
        else:
            set_selected_device_for_user(user_id, None, room_id)
        return {
            "status": "DEVICE_DESELECTED",
            "message": f"{device.get('name') or selected_device_id} was removed from the active selection.",
            "device_id": selected_device_id,
            "device_name": device.get("name") or selected_device_id,
        }

    device = devices[selected_device_id]
    configured_actions = action_mappings.get(selected_device_id) or {}
    action_code = next(
        (action for action, pattern in configured_actions.items() if pattern == sequence_key),
        None,
    )
    if action_code is None:
        return {
            "status": "DEVICE_SELECTED",
            "message": f"{device.get('name') or selected_device_id} remains selected; this sequence is not mapped to one of its tasks.",
            "device_id": selected_device_id,
            "device_name": device.get("name") or selected_device_id,
        }

    value = None
    action = action_code
    if action_code.startswith("SET_SPEED_"):
        action = "SET_SPEED"
        value = int(action_code.rsplit("_", 1)[1])
    action_id = uuid4().hex
    pending = {
        "action_id": action_id,
        "device_id": selected_device_id,
        "action_type": action,
        "value": value,
        "session_id": session_id,
        "intent_sequence": list(sequence),
        "status": "PENDING",
    }
    if room_id == "room_default":
        save_pending_sequence_action(user_id, pending)
    else:
        save_pending_sequence_action(user_id, pending, room_id)
    return {
        "status": "ACTION_PENDING_CONFIRMATION",
        "message": f"{action_code.replace('_', ' ').title()} is mapped for {device.get('name') or selected_device_id}. Confirm to execute it in the virtual environment.",
        "device_id": selected_device_id,
        "device_name": device.get("name") or selected_device_id,
        "action_id": action_id,
        "action_type": action,
        "action_value": value,
    }
