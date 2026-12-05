import pytest

from app.agent.decision_engine import evaluate_context
from app.schemas.agent_decision import AgentDecisionContext, DecisionDeviceContext


def _context(sequence, *, selected=None, state="OFF", confidence=None, pending=False):
    return AgentDecisionContext(
        room_id="room_kitchen",
        twin_version=7,
        intent_sequence=sequence,
        block_confidences=confidence,
        selected_device_id=selected,
        devices={
            "lamp_a": DecisionDeviceContext(
                name="Kitchen lamp",
                device_type="lamp",
                state=state,
                available_actions=["TURN_ON", "TURN_OFF"],
            )
        },
        device_selection={"LEFT": "lamp_a"},
        device_actions={"lamp_a": {"TURN_ON": "RIGHT", "TURN_OFF": "LEFT+RIGHT"}},
        remove_sequence="RIGHT+RIGHT",
        has_pending_action=pending,
    )


def test_context_decision_selects_only_room_mapped_device():
    proposal = evaluate_context(_context(["LEFT"], confidence=[0.91]))

    assert proposal.outcome == "PROPOSE_SELECTION"
    assert proposal.room_id == "room_kitchen"
    assert proposal.device_id == "lamp_a"
    assert proposal.action is None
    assert proposal.confirmation_required is False


def test_context_decision_proposes_mapped_action_but_never_executes_it():
    proposal = evaluate_context(_context(["RIGHT"], selected="lamp_a", confidence=[0.93]))

    assert proposal.outcome == "PROPOSE_ACTION"
    assert proposal.action == "TURN_ON"
    assert proposal.confirmation_required is True


def test_context_decision_proposes_a_configured_device_property():
    context = AgentDecisionContext(
        room_id="room_kitchen",
        twin_version=8,
        intent_sequence=["LEFT", "RIGHT"],
        block_confidences=[0.92, 0.9],
        selected_device_id="air_conditioner_01",
        devices={
            "air_conditioner_01": DecisionDeviceContext(
                name="Bedroom AC",
                device_type="air_conditioner",
                state="ON",
                available_actions=["TURN_ON", "TURN_OFF", "SET_PROPERTY"],
                properties={"mode": "Cool"},
                property_options={"mode": ["Cool", "Heat", "Fan"]},
            ),
        },
        device_actions={"air_conditioner_01": {"SET_PROPERTY:mode:Heat": "LEFT+RIGHT"}},
    )

    proposal = evaluate_context(context)

    assert proposal.outcome == "PROPOSE_ACTION"
    assert proposal.action == "SET_PROPERTY"
    assert proposal.property_name == "mode"
    assert proposal.property_value == "Heat"
    assert proposal.confirmation_required is True


def test_context_decision_respects_current_device_state():
    proposal = evaluate_context(_context(["RIGHT"], selected="lamp_a", state="ON", confidence=[0.93]))

    assert proposal.outcome == "NO_ACTION"
    assert proposal.reason_code == "REQUESTED_STATE_ALREADY_HOLDS"


def test_context_decision_rejects_speed_on_non_fan_device():
    context = _context(["LEFT"], selected="lamp_a", confidence=[0.9])
    context.device_actions["lamp_a"] = {"SET_SPEED_2": "LEFT"}

    proposal = evaluate_context(context)

    assert proposal.outcome == "REJECT"
    assert proposal.reason_code == "ACTION_NOT_SUPPORTED"


def test_context_decision_fails_closed_for_low_or_missing_confidence():
    low = evaluate_context(_context(["RIGHT"], selected="lamp_a", confidence=[0.64]))
    missing = evaluate_context(_context(["RIGHT"], selected="lamp_a"))

    assert low.outcome == "NO_ACTION"
    assert low.reason_code == "LOW_BLOCK_CONFIDENCE"
    assert missing.outcome == "CLARIFY"


def test_context_decision_preserves_pending_action_and_blocks_duplicate_proposal():
    proposal = evaluate_context(_context(["RIGHT"], selected="lamp_a", confidence=[0.9], pending=True))

    assert proposal.outcome == "REJECT"
    assert proposal.reason_code == "PENDING_ACTION_EXISTS"


def test_context_confidences_must_be_finite_and_aligned():
    with pytest.raises(ValueError):
        _context(["LEFT"], confidence=[float("nan")])
    with pytest.raises(ValueError):
        _context(["LEFT", "RIGHT"], confidence=[0.9])
