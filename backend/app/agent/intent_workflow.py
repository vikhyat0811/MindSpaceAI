"""Room-scoped context-aware EEG decisioning with explicit action confirmation."""

from uuid import uuid4

from app.agent.context_builder import build_decision_context
from app.agent.decision_engine import evaluate_context
from app.database.repositories.digital_twin import (
    get_or_create_digital_twin_for_user,
    save_pending_sequence_action,
    set_selected_device_for_user,
)


def process_intent_sequence(
    user_id: str,
    session_id: str,
    sequence: list[str],
    room_id: str | None = None,
    block_confidences: list[float] | None = None,
) -> dict:
    """Evaluate intent against one room snapshot and only persist safe proposals.

    The evaluator is pure. Selection changes are persisted only after a mapped
    proposal, while device actions are stored as pending and still require the
    existing explicit confirmation endpoint before simulation.
    """
    if not sequence:
        return {"status": "NO_BLOCKS", "message": "No complete intent blocks were available."}

    twin = (
        get_or_create_digital_twin_for_user(user_id)
        if room_id in (None, "room_default")
        else get_or_create_digital_twin_for_user(user_id, room_id)
    )
    room_id = twin.get("roomId", room_id or "room_default")
    if block_confidences is None:
        return {
            "status": "CLARIFY",
            "message": "Intent confidence for each six-second block is unavailable; no room or device state was changed.",
            "decision_outcome": "CLARIFY",
            "reason_code": "BLOCK_CONFIDENCE_UNAVAILABLE",
        }

    try:
        context = build_decision_context(twin, sequence, block_confidences)
        proposal = evaluate_context(context)
    except (AttributeError, TypeError, ValueError):
        return {
            "status": "CLARIFY",
            "message": "The current room context could not be validated; no action was proposed.",
            "decision_outcome": "CLARIFY",
            "reason_code": "INVALID_ROOM_CONTEXT",
        }

    outcome = proposal.outcome
    result = {
        "decision_id": proposal.decision_id,
        "decision_outcome": outcome,
        "reason_code": proposal.reason_code,
        "message": proposal.explanation,
        "device_id": proposal.device_id,
        "device_name": proposal.device_name,
        "intent_sequence": proposal.intent_sequence,
        "block_confidences": list(block_confidences),
        "twin_version": proposal.twin_version,
    }

    if outcome == "PROPOSE_SELECTION":
        kwargs = {"expected_version": proposal.twin_version}
        if room_id != "room_default":
            kwargs["room_id"] = room_id
        if not set_selected_device_for_user(user_id, proposal.device_id, **kwargs):
            result.update(status="REJECT", decision_outcome="REJECT", reason_code="ROOM_CHANGED", message="The room changed while this selection was being processed. Reload the room and try again.")
            return result
        result.update(status="DEVICE_SELECTED", message=f"{proposal.device_name} is now selected in this room. Upload another EEG recording to request a task, or use the remove sequence to deselect it.")
        return result

    if outcome == "PROPOSE_DESELECTION":
        kwargs = {"expected_version": proposal.twin_version}
        if room_id != "room_default":
            kwargs["room_id"] = room_id
        if not set_selected_device_for_user(user_id, None, **kwargs):
            result.update(status="REJECT", decision_outcome="REJECT", reason_code="ROOM_CHANGED", message="The room changed while this selection was being processed. Reload the room and try again.")
            return result
        result.update(status="DEVICE_DESELECTED", message=f"{proposal.device_name} was removed from the active selection in this room.")
        return result

    if outcome == "PROPOSE_ACTION":
        action_id = uuid4().hex
        pending = {
            "action_id": action_id,
            "device_id": proposal.device_id,
            "action_type": proposal.action,
            "value": proposal.value,
            "property_name": proposal.property_name,
            "property_value": proposal.property_value,
            "session_id": session_id,
            "intent_sequence": list(sequence),
            "block_confidences": list(block_confidences),
            "status": "PENDING",
            "decision_id": proposal.decision_id,
            "twin_version": proposal.twin_version,
        }
        kwargs = {"expected_version": proposal.twin_version}
        if room_id != "room_default":
            kwargs["room_id"] = room_id
        saved = save_pending_sequence_action(user_id, pending, **kwargs)
        if not saved:
            result.update(
                status="REJECT",
                decision_outcome="REJECT",
                reason_code="ROOM_CHANGED_OR_PENDING_ACTION_EXISTS",
                message="The room changed or another action became pending. Reload the room before trying again.",
                confirmation_required=False,
            )
            return result
        action_description = (
            f"set {proposal.property_name} to {proposal.property_value}"
            if proposal.action == "SET_PROPERTY"
            else proposal.action.replace("_", " ").title()
        )
        result.update(
            status="ACTION_PENDING_CONFIRMATION",
            message=f"{action_description} is mapped for {proposal.device_name}. Review and confirm to apply it in the virtual environment.",
            action_id=action_id,
            action_type=proposal.action,
            action_value=proposal.value,
            property_name=proposal.property_name,
            property_value=proposal.property_value,
            confirmation_required=True,
        )
        return result

    status = outcome if outcome in {"NO_ACTION", "CLARIFY", "REJECT"} else "CLARIFY"
    result["status"] = status
    return result
