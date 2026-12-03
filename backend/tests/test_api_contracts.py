"""Contract checks for the authenticated Android/backend API boundary."""

import io

import numpy as np
import pytest
from pydantic import ValidationError

from app.api.routes_temporal import TemporalChunkRequest, TemporalResetRequest
from app.api.routes_eeg import _parse_recording
from app.main import app
from app.routes.users import IntentActionPreferencesRequest
from app.schemas.actions import ActionRequest
from app.schemas.eeg import EEGWindowRequest


def test_authentication_and_session_routes_are_registered():
    paths = app.openapi()["paths"]

    assert "/api/auth/register" in paths
    assert "/api/auth/login" in paths
    assert "/api/database/sessions" in paths
    assert "/api/users/me" in paths


def test_android_eeg_and_temporal_endpoints_have_expected_methods_and_context():
    paths = app.openapi()["paths"]

    assert "post" in paths["/api/eeg/predict"]
    assert "get" not in paths["/api/eeg/predict"]
    assert "post" in paths["/api/eeg/upload"]
    upload_parameters = {item["name"] for item in paths["/api/eeg/upload"]["post"]["parameters"]}
    assert {"file_name", "session_id"}.issubset(upload_parameters)
    assert "room_id" in upload_parameters
    assert "session_id" in EEGWindowRequest.model_fields
    assert TemporalChunkRequest.model_fields["session_id"].is_required()
    assert TemporalResetRequest.model_fields["session_id"].is_required()


def test_room_management_and_per_room_digital_twin_routes_are_registered():
    paths = app.openapi()["paths"]
    assert {"get", "post"}.issubset(paths["/api/virtual-rooms"])
    assert "delete" in paths["/api/virtual-rooms/{room_id}"]
    assert "get" in paths["/api/digital-twin/rooms"]
    assert "post" in paths["/api/digital-twin/analyze-room"]
    scan_parameters = {item["name"] for item in paths["/api/digital-twin/analyze-room"]["post"]["parameters"]}
    assert {"room_id", "file_name"}.issubset(scan_parameters)
    assert "post" in paths["/api/virtual-environment/devices/import"]
    assert any(
        item["name"] == "room_id"
        for item in paths["/api/digital-twin"]["get"]["parameters"]
    )


def test_action_request_requires_session_and_persisted_intent_without_user_id():
    request = ActionRequest(
        action_type="TURN_ON",
        device_id="lamp_01",
        confirmed=True,
        intent_event_id="event-1",
        session_id="0123456789abcdef01234567",
    )

    assert request.action_type.value == "TURN_ON"
    assert "user_id" not in ActionRequest.model_fields
    with pytest.raises(ValidationError):
        ActionRequest(
            action_type="TURN_ON",
            device_id="lamp_01",
            confirmed=True,
            intent_event_id="event-1",
            session_id="0123456789abcdef01234567",
            user_id="client-controlled",
        )


def test_intent_action_preference_contract_accepts_only_mapping_fields():
    request = IntentActionPreferencesRequest.model_validate({
        "intent_to_action": {
            "LEFT": {"tool": "TURN_ON", "target_device_id": "lamp_01"},
        },
    })

    assert request.intent_to_action["LEFT"].target_device_id == "lamp_01"
    with pytest.raises(ValidationError):
        IntentActionPreferencesRequest.model_validate({
            "intent_to_action": {
                "LEFT": {"tool": "RUN_SHELL", "target_device_id": "lamp_01"},
            },
        })


def test_numeric_csv_recording_accepts_channel_first_and_channel_last_matrices():
    channel_first = np.zeros((20, 1500), dtype=np.float32)
    channel_first_stream = io.StringIO()
    np.savetxt(channel_first_stream, channel_first, delimiter=",")

    parsed_first = _parse_recording(channel_first_stream.getvalue().encode(), "recording.csv")
    assert parsed_first.shape == (20, 1500)

    channel_last_stream = io.StringIO()
    np.savetxt(channel_last_stream, channel_first.T, delimiter=",")
    parsed_last = _parse_recording(channel_last_stream.getvalue().encode(), "recording.csv")
    assert parsed_last.shape == (20, 1500)


def test_csv_recording_rejects_wrong_channel_count():
    stream = io.StringIO()
    np.savetxt(stream, np.zeros((19, 1500)), delimiter=",")

    with pytest.raises(ValueError, match="20 channels"):
        _parse_recording(stream.getvalue().encode(), "recording.csv")
