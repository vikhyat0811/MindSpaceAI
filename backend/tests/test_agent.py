from app.schemas.agent import AgentDecisionRequest, AgentDecisionResponse
from app.schemas.intent import IntentEventSchema


def test_intent_event_can_be_used_by_agent_contract():
    event = IntentEventSchema(
        intent="LEFT",
        confidence=0.90,
        source_window_index=10,
        start_time=40.0,
        end_time=44.0,
        event_type="INTENT_CONFIRMED",
    )

    request = AgentDecisionRequest(intent_event=event)

    assert request.intent_event.intent == "LEFT"
    assert request.intent_event.confidence == 0.90


def test_agent_response_contract():
    response = AgentDecisionResponse(
        decision_id="dec-test-001",
        intent="LEFT",
        suggested_action="TURN_ON",
        target_device_id="device-001",
        target_device_name="Light",
        reasoning="Test decision",
        confidence=0.90,
        requires_confirmation=True,
    )

    assert response.decision_id == "dec-test-001"
    assert response.requires_confirmation is True
