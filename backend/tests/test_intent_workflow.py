from collections import OrderedDict
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from bson import ObjectId
from fastapi import HTTPException

from app.agent import intent_workflow
from app.api import routes_virtual_environment
from app.database.repositories import digital_twin as digital_twin_repository
from app.routes import users as user_routes
from app.schemas.intent_workflow import IntentWorkflowMapping
from app.schemas.workflow import SequenceActionConfirmationRequest
from app.temporal_engine.config import TemporalEngineConfig
from app.temporal_engine.engine import TemporalEngine
from app.virtual_environment import service as virtual_environment_service


def _prediction(label: str, confidence: float = 0.9) -> dict:
    return {
        "prediction": label,
        "class_id": 0 if label == "LEFT" else 1,
        "left_probability": confidence if label == "LEFT" else 1.0 - confidence,
        "right_probability": confidence if label == "RIGHT" else 1.0 - confidence,
        "confidence": confidence,
    }


@pytest.mark.parametrize(
    ("labels", "expected"),
    [
        (["LEFT", "LEFT", "LEFT", "R", "R", "R", "R", "R"], ["LEFT", "RIGHT", "RIGHT"]),
        (["LEFT", "LEFT", "LEFT", "LEFT", "LEFT", "R", "R", "R"], ["LEFT", "LEFT", "RIGHT"]),
    ],
)
def test_six_second_block_majority_sequence_without_eeg_model(monkeypatch, labels, expected):
    from app.temporal_engine import windowing

    normalized_labels = ["RIGHT" if item == "R" else item for item in labels]
    outputs = iter(normalized_labels)
    monkeypatch.setattr(windowing, "predict_eeg", lambda _window: _prediction(next(outputs)))
    engine = TemporalEngine(TemporalEngineConfig())

    batch = engine.push_with_predictions(np.zeros((20, 4500), dtype=np.float32), end_of_stream=True)

    assert len(batch.window_predictions) == 8
    assert batch.intent_sequence == expected
    assert batch.complete_intent_sequence == expected


def _twin_devices():
    return OrderedDict(
        [
            ("lamp_01", {"name": "Lamp", "deviceType": "lamp", "availableActions": ["TURN_ON", "TURN_OFF"]}),
            ("fan_01", {"name": "Fan", "deviceType": "fan", "availableActions": ["TURN_ON", "TURN_OFF", "SET_SPEED"]}),
            ("tv_01", {"name": "TV", "deviceType": "tv", "availableActions": ["TURN_ON", "TURN_OFF"]}),
        ]
    )


def test_auto_map_assigns_device_task_and_unique_remove_patterns(monkeypatch):
    monkeypatch.setattr(
        user_routes,
        "get_or_create_digital_twin_for_user",
        lambda _user_id: {"objectStates": _twin_devices()},
    )
    monkeypatch.setattr(user_routes, "_save_workflow_preferences", lambda _user, mapping: mapping.model_dump())

    mapping = user_routes.auto_map_intent_workflow({"_id": "user-1"})

    assert mapping["device_selection"] == {"LEFT": "lamp_01", "RIGHT": "fan_01", "LEFT+LEFT": "tv_01"}
    assert mapping["device_actions"]["fan_01"]["SET_SPEED_2"] == "LEFT+RIGHT"
    assert mapping["remove_sequence"] not in {
        sequence
        for action_map in mapping["device_actions"].values()
        for sequence in action_map.values()
    }


def test_auto_map_supports_more_than_the_previous_fixed_sequence_catalog(monkeypatch):
    devices = OrderedDict(
        (f"custom_{index}", {
            "name": f"Custom device {index}",
            "deviceType": "smart_plug",
            "availableActions": ["TURN_ON", "TURN_OFF"],
        })
        for index in range(70)
    )
    monkeypatch.setattr(user_routes, "get_or_create_digital_twin_for_user", lambda _id: {"objectStates": devices})
    monkeypatch.setattr(user_routes, "_save_workflow_preferences", lambda _user, mapping: mapping.model_dump())

    mapping = user_routes.auto_map_intent_workflow({"_id": "user-1"})

    assert len(mapping["device_selection"]) == 70
    assert set(mapping["device_selection"].values()) == set(devices)
    assert len(set(mapping["device_selection"])) == 70
    assert len(list(mapping["device_selection"])[-1].split("+")) > 5


def test_custom_device_type_and_name_can_be_added(monkeypatch):
    user_id = str(ObjectId())
    monkeypatch.setattr(
        routes_virtual_environment,
        "get_or_create_digital_twin_for_user",
        lambda _id: {"objectStates": {"lamp_01": {}}},
    )
    persisted = {}

    def add_device(_user_id, device_id, device):
        persisted.update(device_id=device_id, device=device)
        return True

    monkeypatch.setattr(routes_virtual_environment, "add_device_for_user", add_device)
    result = routes_virtual_environment.add_virtual_device(
        routes_virtual_environment.DeviceCreateRequest(device_type="air conditioner", name="Bedroom AC"),
        current_user={"_id": user_id},
    )

    assert result["device_id"].startswith("air_conditioner_")
    assert persisted["device"]["name"] == "Bedroom AC"
    assert persisted["device"]["deviceType"] == "air_conditioner"
    assert persisted["device"]["availableActions"] == ["TURN_ON", "TURN_OFF"]


def test_workflow_mapping_requires_all_devices_and_supported_actions(monkeypatch):
    monkeypatch.setattr(user_routes, "get_or_create_digital_twin_for_user", lambda _id: {"objectStates": _twin_devices()})

    incomplete = IntentWorkflowMapping(
        device_selection={"LEFT": "lamp_01"},
        device_actions={"lamp_01": {"TURN_ON": "RIGHT", "TURN_OFF": "LEFT+RIGHT"}},
        remove_sequence="RIGHT+RIGHT",
    )
    with pytest.raises(HTTPException) as error:
        user_routes._save_workflow_preferences({"_id": str(ObjectId()), "preferences": {}}, incomplete)
    assert error.value.status_code == 422


def test_intent_sequence_selects_device_then_creates_mapped_task(monkeypatch):
    user = {
        "preferences": {
            "agentic_ai": {
                "intent_workflow": {
                    "device_selection": {"RIGHT": "fan_01"},
                    "device_actions": {"fan_01": {"SET_SPEED_2": "LEFT+RIGHT"}},
                    "remove_sequence": "RIGHT+RIGHT",
                },
            },
        },
    }
    twin = {
        "objectStates": _twin_devices(),
        "intentWorkflow": user["preferences"]["agentic_ai"]["intent_workflow"],
    }
    set_selected = Mock()
    save_pending = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)
    monkeypatch.setattr(intent_workflow, "save_pending_sequence_action", save_pending)

    selected = intent_workflow.process_intent_sequence("user-1", "session-1", ["RIGHT"])
    assert selected["status"] == "DEVICE_SELECTED"
    assert selected["device_id"] == "fan_01"
    set_selected.assert_called_once_with("user-1", "fan_01")

    twin["selectedDeviceId"] = "fan_01"
    pending = intent_workflow.process_intent_sequence("user-1", "session-1", ["LEFT", "RIGHT"])
    assert pending["status"] == "ACTION_PENDING_CONFIRMATION"
    assert pending["action_type"] == "SET_SPEED"
    assert pending["action_value"] == 2
    saved = save_pending.call_args.args[1]
    assert saved["session_id"] == "session-1"
    assert saved["status"] == "PENDING"


def test_custom_device_can_be_selected_and_receive_a_mapped_task(monkeypatch):
    device_id = "air_conditioner_abc123"
    device = {
        "name": "Bedroom AC",
        "deviceType": "air_conditioner",
        "availableActions": ["TURN_ON", "TURN_OFF"],
    }
    user = {"preferences": {"agentic_ai": {"intent_workflow": {
        "device_selection": {"LEFT+RIGHT+LEFT": device_id},
        "device_actions": {device_id: {"TURN_ON": "RIGHT+LEFT+RIGHT"}},
        "remove_sequence": "RIGHT+RIGHT",
    }}}}
    twin = {"objectStates": {device_id: device}, "intentWorkflow": user["preferences"]["agentic_ai"]["intent_workflow"]}
    set_selected = Mock()
    save_pending = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)
    monkeypatch.setattr(intent_workflow, "save_pending_sequence_action", save_pending)

    selection = intent_workflow.process_intent_sequence("user-1", "session-1", ["LEFT", "RIGHT", "LEFT"])
    assert selection["status"] == "DEVICE_SELECTED"
    assert selection["device_id"] == device_id

    twin["selectedDeviceId"] = device_id
    task = intent_workflow.process_intent_sequence(
        "user-1", "session-1", ["RIGHT", "LEFT", "RIGHT"]
    )
    assert task["status"] == "ACTION_PENDING_CONFIRMATION"
    assert task["device_id"] == device_id
    assert task["action_type"] == "TURN_ON"


def test_remove_sequence_deselects_selected_device(monkeypatch):
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: {
        "objectStates": _twin_devices(), "selectedDeviceId": "fan_01",
        "intentWorkflow": {"remove_sequence": "RIGHT+RIGHT"},
    })
    set_selected = Mock()
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)

    result = intent_workflow.process_intent_sequence("user-1", "session-1", ["RIGHT", "RIGHT"])

    assert result["status"] == "DEVICE_DESELECTED"
    assert result["device_id"] == "fan_01"
    set_selected.assert_called_once_with("user-1", None)


def test_room_intent_workflow_uses_only_the_requested_room(monkeypatch):
    room_id = "room_bedroom"
    twin = {
        "roomId": room_id,
        "objectStates": {"lamp_bedroom": {"name": "Bedside lamp"}},
        "intentWorkflow": {"device_selection": {"LEFT+RIGHT": "lamp_bedroom"}},
    }
    load_twin = Mock(return_value=twin)
    set_selected = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", load_twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)

    result = intent_workflow.process_intent_sequence(
        "user-1", "session-1", ["LEFT", "RIGHT"], room_id=room_id,
    )

    assert result["status"] == "DEVICE_SELECTED"
    load_twin.assert_called_once_with("user-1", room_id)
    set_selected.assert_called_once_with("user-1", "lamp_bedroom", room_id)


def test_legacy_twin_is_copied_into_default_room_without_removing_source(monkeypatch):
    user_id = ObjectId()
    legacy = {
        "_id": ObjectId(),
        "userId": user_id,
        "environmentId": "legacy-env",
        "environmentName": "Old room",
        "objectStates": _twin_devices(),
        "version": 7,
    }
    class Collection:
        def __init__(self, doc=None):
            self.doc = doc
        def find_one(self, query, projection=None):
            if query.get("roomId") == "room_default":
                return self.doc
            return self.doc
        def find_one_and_update(self, query, update, **_kwargs):
            self.doc = {"_id": ObjectId(), **update["$setOnInsert"]}
            return self.doc

    legacy_collection = Collection(legacy)
    rooms_collection = Collection()
    user_collection = Collection({"_id": user_id, "preferences": {"agentic_ai": {}}})
    database = {"digital_twin": legacy_collection, "digital_twin_rooms": rooms_collection, "users": user_collection}
    monkeypatch.setattr(digital_twin_repository, "get_database", lambda: database)

    migrated = digital_twin_repository.get_or_create_digital_twin_for_user(str(user_id))

    assert migrated["roomId"] == "room_default"
    assert migrated["environmentName"] == "Old room"
    assert migrated["version"] == 7
    assert legacy_collection.doc is legacy


def test_virtual_environment_hydrates_added_devices_and_omits_removed_ones():
    document = {
        "environmentId": "env-001",
        "environmentName": "My room",
        "objectStates": {
            "lamp_custom": {
                "name": "Reading lamp",
                "deviceType": "lamp",
                "state": "OFF",
                "position": [2.0, 3.0],
                "availableActions": ["TURN_ON", "TURN_OFF"],
            },
        },
        "selectedDeviceId": "lamp_custom",
    }

    environment = virtual_environment_service.VirtualEnvironmentService._hydrate_environment(document)
    state = environment.get_state()

    assert list(state.objects) == ["lamp_custom"]
    assert state.objects["lamp_custom"].name == "Reading lamp"
    assert state.selected_device_id == "lamp_custom"


def test_confirmed_sequence_task_updates_twin_and_writes_action_log(monkeypatch):
    device = {
        "name": "Fan",
        "deviceType": "fan",
        "state": "OFF",
        "speed": 1,
        "position": [4.0, 3.0],
        "availableActions": ["TURN_ON", "TURN_OFF", "SET_SPEED"],
    }
    twin = {"environmentId": "env-001", "objectStates": {"fan_01": device}, "version": 4}
    logs = []
    monkeypatch.setattr(virtual_environment_service, "get_or_create_digital_twin_for_user", lambda _id: twin)

    def update_state(**kwargs):
        assert kwargs["expected_version"] == twin["version"]
        current = twin["objectStates"][kwargs["device_id"]]
        assert current["state"] == kwargs["expected_state"]
        current["state"] = kwargs["state"]
        if kwargs["speed"] is not None:
            current["speed"] = kwargs["speed"]
        twin["version"] += 1
        twin["lastExecution"] = kwargs["last_execution"]
        return True

    monkeypatch.setattr(virtual_environment_service, "update_device_state_for_user", update_state)
    monkeypatch.setattr(virtual_environment_service, "create_log", lambda **entry: logs.append(entry))

    result = virtual_environment_service.VirtualEnvironmentService("user-1").execute_action(
        action="SET_SPEED",
        target="fan_01",
        session_id="session-1",
        trigger="eeg_sequence:action-1",
        value=2,
    )

    assert result["success"] is True
    assert twin["objectStates"]["fan_01"]["state"] == "ON"
    assert twin["objectStates"]["fan_01"]["speed"] == 2
    assert logs[0]["action_type"] == "SET_SPEED"
    assert logs[0]["trigger"] == "eeg_sequence:action-1"


def test_custom_device_on_off_execution_uses_the_shared_twin_path(monkeypatch):
    device = {
        "name": "Bedroom AC",
        "deviceType": "air_conditioner",
        "state": "OFF",
        "position": [1.0, 2.0],
        "availableActions": ["TURN_ON", "TURN_OFF"],
    }
    twin = {"environmentId": "env-001", "objectStates": {"air_conditioner_abc123": device}, "version": 2}
    logs = []
    monkeypatch.setattr(virtual_environment_service, "get_or_create_digital_twin_for_user", lambda _id: twin)

    def update_state(**kwargs):
        assert kwargs["device_id"] == "air_conditioner_abc123"
        assert kwargs["expected_version"] == twin["version"]
        device["state"] = kwargs["state"]
        twin["version"] += 1
        return True

    monkeypatch.setattr(virtual_environment_service, "update_device_state_for_user", update_state)
    monkeypatch.setattr(virtual_environment_service, "create_log", lambda **entry: logs.append(entry))

    result = virtual_environment_service.VirtualEnvironmentService("user-1").execute_action(
        action="TURN_ON",
        target="air_conditioner_abc123",
        session_id="session-1",
    )

    assert result["success"] is True
    assert device["state"] == "ON"
    assert logs[0]["device_name"] == "Bedroom AC"


def test_sequence_confirmation_endpoint_checks_and_executes_pending_action(monkeypatch):
    pending = {
        "action_id": "action-1",
        "device_id": "lamp_01",
        "action_type": "TURN_ON",
        "session_id": "session-1",
        "status": "PENDING",
    }
    fake_service = Mock()
    fake_service.execute_action.return_value = {
        "message": "Lamp turned on",
        "object_state": {"state": "ON"},
    }
    monkeypatch.setattr(routes_virtual_environment, "get_session_for_user", lambda *_args, **_kwargs: {"_id": "session-1"})
    monkeypatch.setattr(routes_virtual_environment, "claim_pending_sequence_action", lambda *_args: {"pendingSequenceAction": pending})
    clear_pending = Mock()
    monkeypatch.setattr(routes_virtual_environment, "clear_pending_sequence_action", clear_pending)
    monkeypatch.setattr(routes_virtual_environment, "get_virtual_environment_service", lambda _id: fake_service)

    response = routes_virtual_environment.confirm_sequence_action(
        SequenceActionConfirmationRequest(action_id="action-1", session_id="session-1", confirmed=True),
        current_user={"_id": str(ObjectId())},
    )

    assert response.success is True
    assert response.new_state == "ON"
    fake_service.execute_action.assert_called_once()
    clear_pending.assert_called_once()
