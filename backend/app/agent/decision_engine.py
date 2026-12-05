"""Deterministic, side-effect-free context-aware action proposal evaluator."""

from math import isfinite
from uuid import uuid4

from app.schemas.agent_decision import AgentDecisionContext, AgentDecisionProposal


DEFAULT_MIN_BLOCK_CONFIDENCE = 0.65


def evaluate_context(
    context: AgentDecisionContext,
    min_block_confidence: float = DEFAULT_MIN_BLOCK_CONFIDENCE,
) -> AgentDecisionProposal:
    """Return a safe proposal; never writes to MongoDB or executes an action.

    Context without validated per-block confidence fails closed. This evaluator
    is called by the authenticated workflow, but it remains pure: persistence
    and execution are handled by separate server-side code.
    """
    if not isfinite(min_block_confidence) or not 0.0 <= min_block_confidence <= 1.0:
        raise ValueError("min_block_confidence must be between 0 and 1.")
    sequence = list(context.intent_sequence)
    sequence_key = "+".join(sequence)

    def result(outcome, reason, explanation, device_id=None, action=None, value=None, confirm=False,
               property_name=None, property_value=None):
        device = context.devices.get(device_id) if device_id else None
        return AgentDecisionProposal(
            decision_id=uuid4().hex,
            room_id=context.room_id,
            twin_version=context.twin_version,
            intent_sequence=sequence,
            outcome=outcome,
            device_id=device_id,
            device_name=device.name if device else None,
            action=action,
            value=value,
            property_name=property_name,
            property_value=property_value,
            confirmation_required=confirm,
            reason_code=reason,
            explanation=explanation,
        )

    if not sequence:
        return result("NO_ACTION", "NO_COMPLETE_BLOCKS", "No complete intent blocks are available.")
    if context.has_pending_action:
        return result("REJECT", "PENDING_ACTION_EXISTS", "Resolve the existing pending action before making another proposal.")
    if context.block_confidences is None:
        return result("CLARIFY", "BLOCK_CONFIDENCE_UNAVAILABLE", "Intent-block confidence is unavailable, so no action was proposed.")
    if any(confidence < min_block_confidence for confidence in context.block_confidences):
        return result("NO_ACTION", "LOW_BLOCK_CONFIDENCE", "At least one intent block is below the configured confidence threshold.")

    selected = context.selected_device_id
    if selected is not None and selected not in context.devices:
        return result("REJECT", "SELECTED_DEVICE_NOT_IN_ROOM", "The selected device is not present in this room snapshot.")

    if selected is None:
        target_id = context.device_selection.get(sequence_key)
        if target_id is None:
            return result("CLARIFY", "NO_SELECTION_MAPPING", "This sequence is not mapped to select a device in this room.")
        device = context.devices.get(target_id)
        if device is None:
            return result("REJECT", "MAPPED_DEVICE_NOT_IN_ROOM", "The selection mapping points to a device outside this room.")
        return result("PROPOSE_SELECTION", "MAPPED_DEVICE_SELECTION", f"Select {device.name} in this room.", target_id)

    selected_device = context.devices[selected]
    if context.remove_sequence and sequence_key == context.remove_sequence:
        return result("PROPOSE_DESELECTION", "MAPPED_DEVICE_DESELECTION", f"Clear {selected_device.name} as the selected device.", selected)

    configured = context.device_actions.get(selected, {})
    action_code = next((code for code, pattern in configured.items() if pattern == sequence_key), None)
    if action_code is None:
        return result("NO_ACTION", "NO_TASK_MAPPING", "This sequence is not mapped to a task for the selected device.", selected)

    action = action_code
    value = None
    property_name = None
    property_value = None
    if action_code.startswith("SET_SPEED_"):
        raw_value = action_code.removeprefix("SET_SPEED_")
        if raw_value not in {"1", "2", "3"}:
            return result("REJECT", "INVALID_ACTION_VALUE", "The configured Fan speed is outside the supported range.", selected)
        action = "SET_SPEED"
        value = int(raw_value)
    elif action_code.startswith("SET_PROPERTY:"):
        parts = action_code.split(":", 2)
        if len(parts) != 3:
            return result("REJECT", "INVALID_PROPERTY_ACTION", "The configured device setting action is invalid.", selected)
        _, property_name, property_value = parts
        options = selected_device.property_options.get(property_name)
        if not property_name or options is None or property_value not in options:
            return result("REJECT", "UNSUPPORTED_PROPERTY_VALUE", "The configured setting value is not supported by this device.", selected)
        action = "SET_PROPERTY"

    if action not in selected_device.available_actions:
        return result("REJECT", "ACTION_NOT_SUPPORTED", "The selected device does not support this action.", selected)
    if action == "SET_SPEED" and selected_device.device_type.lower() != "fan":
        return result("REJECT", "ACTION_NOT_SUPPORTED", "Speed can only be set on a Fan.", selected)

    if action == "TURN_ON" and selected_device.state == "ON":
        return result("NO_ACTION", "REQUESTED_STATE_ALREADY_HOLDS", f"{selected_device.name} is already on.", selected)
    if action == "TURN_OFF" and selected_device.state == "OFF":
        return result("NO_ACTION", "REQUESTED_STATE_ALREADY_HOLDS", f"{selected_device.name} is already off.", selected)
    if action == "SET_SPEED" and selected_device.properties.get("speed") == value:
        return result("NO_ACTION", "REQUESTED_STATE_ALREADY_HOLDS", f"{selected_device.name} is already set to speed {value}.", selected)
    if action == "SET_PROPERTY" and str(selected_device.properties.get(property_name)) == property_value:
        return result("NO_ACTION", "REQUESTED_PROPERTY_ALREADY_HOLDS", f"{selected_device.name} {property_name} is already set to {property_value}.", selected)

    return result(
        "PROPOSE_ACTION",
        "MAPPED_ACTION_REQUIRES_CONFIRMATION",
        f"{action.replace('_', ' ').title()} is mapped for {selected_device.name}; confirmation is required.",
        selected,
        action,
        value,
        confirm=True,
        property_name=property_name,
        property_value=property_value,
    )
