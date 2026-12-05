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
    assert len(batch.intent_blocks) == len(expected)
    assert all(block.prediction == label for block, label in zip(batch.intent_blocks, expected))
    assert all(block.confidence >= 0.65 for block in batch.intent_blocks)


def _twin_devices():
    return OrderedDict(
        [
            ("lamp_01", {"name": "Lamp", "deviceType": "lamp", "state": "OFF", "availableActions": ["TURN_ON", "TURN_OFF"]}),
            ("fan_01", {"name": "Fan", "deviceType": "fan", "state": "OFF", "speed": 1, "availableActions": ["TURN_ON", "TURN_OFF", "SET_SPEED"]}),
            ("tv_01", {"name": "TV", "deviceType": "tv", "state": "OFF", "availableActions": ["TURN_ON", "TURN_OFF"]}),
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


def test_added_device_persists_configurable_state_values(monkeypatch):
    user_id = str(ObjectId())
    monkeypatch.setattr(
        routes_virtual_environment,
        "get_or_create_digital_twin_for_user",
        lambda _id: {"objectStates": {}},
    )
    persisted = {}
    monkeypatch.setattr(
        routes_virtual_environment,
        "add_device_for_user",
        lambda _user_id, _device_id, device: persisted.update(device) or True,
    )
    request = routes_virtual_environment.DeviceCreateRequest(
        device_type="air conditioner",
        name="Bedroom AC",
        additional_states=[
            routes_virtual_environment.AdditionalDeviceState(
                name="Mode", options=["Cool", "Heat", "Fan"], initial_value="Cool"
            ),
            routes_virtual_environment.AdditionalDeviceState(
                name="Temperature", options=["20", "22", "24"], initial_value="22"
            ),
        ],
    )

    routes_virtual_environment.add_virtual_device(request, current_user={"_id": user_id})

    assert persisted["state"] == "OFF"
    assert persisted["availableActions"] == ["TURN_ON", "TURN_OFF", "SET_PROPERTY"]
    assert persisted["properties"] == {"mode": "Cool", "temperature": "22"}
    assert persisted["propertyOptions"]["mode"] == ["Cool", "Heat", "Fan"]
    assert persisted["propertyLabels"]["temperature"] == "Temperature"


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


def test_workflow_mapping_accepts_configured_property_values(monkeypatch):
    twin = {
        "objectStates": {
            "ac_01": {
                "name": "Bedroom AC",
                "deviceType": "air_conditioner",
                "state": "OFF",
                "availableActions": ["TURN_ON", "TURN_OFF", "SET_PROPERTY"],
                "properties": {"mode": "Cool"},
                "propertyOptions": {"mode": ["Cool", "Heat"]},
            },
        },
    }
    monkeypatch.setattr(user_routes, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(user_routes, "save_room_intent_workflow", lambda *_args: True)
    mapping = IntentWorkflowMapping(
        device_selection={"LEFT": "ac_01"},
        device_actions={
            "ac_01": {
                "TURN_ON": "RIGHT",
                "TURN_OFF": "LEFT+LEFT",
                "SET_PROPERTY:mode:Cool": "LEFT+RIGHT",
                "SET_PROPERTY:mode:Heat": "RIGHT+LEFT",
            },
        },
        remove_sequence="RIGHT+RIGHT",
    )

    saved = user_routes._save_workflow_preferences({"_id": str(ObjectId())}, mapping)

    assert saved["device_actions"]["ac_01"]["SET_PROPERTY:mode:Heat"] == "RIGHT+LEFT"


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
        "roomId": "room_default",
        "version": 1,
        "objectStates": _twin_devices(),
        "intentWorkflow": user["preferences"]["agentic_ai"]["intent_workflow"],
    }
    set_selected = Mock()
    save_pending = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)
    monkeypatch.setattr(intent_workflow, "save_pending_sequence_action", save_pending)

    selected = intent_workflow.process_intent_sequence("user-1", "session-1", ["RIGHT"], block_confidences=[0.9])
    assert selected["status"] == "DEVICE_SELECTED"
    assert selected["device_id"] == "fan_01"
    set_selected.assert_called_once_with("user-1", "fan_01", expected_version=1)

    twin["selectedDeviceId"] = "fan_01"
    pending = intent_workflow.process_intent_sequence("user-1", "session-1", ["LEFT", "RIGHT"], block_confidences=[0.9, 0.9])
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
    device["state"] = "OFF"
    twin = {"roomId": "room_default", "version": 1, "objectStates": {device_id: device}, "intentWorkflow": user["preferences"]["agentic_ai"]["intent_workflow"]}
    set_selected = Mock()
    save_pending = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)
    monkeypatch.setattr(intent_workflow, "save_pending_sequence_action", save_pending)

    selection = intent_workflow.process_intent_sequence("user-1", "session-1", ["LEFT", "RIGHT", "LEFT"], block_confidences=[0.9, 0.9, 0.9])
    assert selection["status"] == "DEVICE_SELECTED"
    assert selection["device_id"] == device_id

    twin["selectedDeviceId"] = device_id
    task = intent_workflow.process_intent_sequence(
        "user-1", "session-1", ["RIGHT", "LEFT", "RIGHT"], block_confidences=[0.9, 0.9, 0.9]
    )
    assert task["status"] == "ACTION_PENDING_CONFIRMATION"
    assert task["device_id"] == device_id
    assert task["action_type"] == "TURN_ON"


def test_remove_sequence_deselects_selected_device(monkeypatch):
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: {
        "roomId": "room_default", "version": 1,
        "objectStates": _twin_devices(), "selectedDeviceId": "fan_01",
        "intentWorkflow": {"remove_sequence": "RIGHT+RIGHT"},
    })
    set_selected = Mock()
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)

    result = intent_workflow.process_intent_sequence("user-1", "session-1", ["RIGHT", "RIGHT"], block_confidences=[0.9, 0.9])

    assert result["status"] == "DEVICE_DESELECTED"
    assert result["device_id"] == "fan_01"
    set_selected.assert_called_once_with("user-1", None, expected_version=1)


def test_room_intent_workflow_uses_only_the_requested_room(monkeypatch):
    room_id = "room_bedroom"
    twin = {
        "roomId": room_id,
        "version": 1,
        "objectStates": {"lamp_bedroom": {"name": "Bedside lamp", "state": "OFF", "availableActions": ["TURN_ON", "TURN_OFF"]}},
        "intentWorkflow": {"device_selection": {"LEFT+RIGHT": "lamp_bedroom"}},
    }
    load_twin = Mock(return_value=twin)
    set_selected = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", load_twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)

    result = intent_workflow.process_intent_sequence(
        "user-1", "session-1", ["LEFT", "RIGHT"], room_id=room_id, block_confidences=[0.9, 0.9],
    )

    assert result["status"] == "DEVICE_SELECTED"
    load_twin.assert_called_once_with("user-1", room_id)
    set_selected.assert_called_once_with(
        "user-1", "lamp_bedroom", room_id=room_id, expected_version=1
    )


def test_workflow_fails_closed_without_block_confidence(monkeypatch):
    twin = {
        "roomId": "room_default",
        "version": 1,
        "objectStates": _twin_devices(),
        "intentWorkflow": {"device_selection": {"LEFT": "lamp_01"}},
    }
    set_selected = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "set_selected_device_for_user", set_selected)

    result = intent_workflow.process_intent_sequence("user-1", "session-1", ["LEFT"])

    assert result["status"] == "CLARIFY"
    set_selected.assert_not_called()


def test_workflow_does_not_discard_existing_pending_action(monkeypatch):
    twin = {
        "roomId": "room_default",
        "version": 8,
        "objectStates": _twin_devices(),
        "selectedDeviceId": "lamp_01",
        "pendingSequenceAction": {"action_id": "keep-me", "status": "PENDING"},
        "intentWorkflow": {"device_actions": {"lamp_01": {"TURN_ON": "LEFT"}}},
    }
    save_pending = Mock()
    monkeypatch.setattr(intent_workflow, "get_or_create_digital_twin_for_user", lambda _id: twin)
    monkeypatch.setattr(intent_workflow, "save_pending_sequence_action", save_pending)

    result = intent_workflow.process_intent_sequence(
        "user-1", "session-1", ["LEFT"], block_confidences=[0.95]
    )

    assert result["status"] == "REJECT"
    assert result["reason_code"] == "PENDING_ACTION_EXISTS"
    assert twin["pendingSequenceAction"]["action_id"] == "keep-me"
    save_pending.assert_not_called()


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


def test_configured_property_action_persists_and_logs(monkeypatch):
    device = {
        "name": "Bedroom AC",
        "deviceType": "air_conditioner",
        "state": "ON",
        "position": [1.0, 2.0],
        "availableActions": ["TURN_ON", "TURN_OFF", "SET_PROPERTY"],
        "properties": {"mode": "Cool"},
        "propertyOptions": {"mode": ["Cool", "Heat"]},
        "propertyLabels": {"mode": "Mode"},
    }
    twin = {"environmentId": "env-001", "objectStates": {"ac_01": device}, "version": 2}
    logs = []
    monkeypatch.setattr(virtual_environment_service, "get_or_create_digital_twin_for_user", lambda *_args: twin)

    def update_state(**kwargs):
        current = twin["objectStates"][kwargs["device_id"]]
        assert kwargs["expected_state"] == current["state"]
        current["state"] = kwargs["state"]
        current["properties"] = kwargs["properties"]
        twin["version"] += 1
        twin["lastExecution"] = kwargs["last_execution"]
        return True

    monkeypatch.setattr(virtual_environment_service, "update_device_state_for_user", update_state)
    monkeypatch.setattr(virtual_environment_service, "create_log", lambda **entry: logs.append(entry))

    result = virtual_environment_service.VirtualEnvironmentService("user-1").execute_action(
        action="SET_PROPERTY",
        target="ac_01",
        session_id="session-1",
        property_name="mode",
        property_value="Heat",
    )

    assert result["success"] is True
    assert twin["objectStates"]["ac_01"]["properties"]["mode"] == "Heat"
    assert logs[0]["action_type"] == "SET_PROPERTY"
    assert logs[0]["details"]["properties"]["mode"] == "Heat"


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


def test_sequence_confirmation_rejects_proposal_after_room_version_changes(monkeypatch):
    pending = {
        "action_id": "action-stale",
        "device_id": "lamp_01",
        "action_type": "TURN_ON",
        "session_id": "session-1",
        "twin_version": 4,
        "status": "PENDING",
    }
    fake_service = Mock()
    monkeypatch.setattr(routes_virtual_environment, "get_session_for_user", lambda *_args, **_kwargs: {"_id": "session-1"})
    monkeypatch.setattr(
        routes_virtual_environment,
        "claim_pending_sequence_action",
        lambda *_args, **_kwargs: {"version": 8, "pendingSequenceAction": pending},
    )
    clear_pending = Mock()
    monkeypatch.setattr(routes_virtual_environment, "clear_pending_sequence_action", clear_pending)
    monkeypatch.setattr(routes_virtual_environment, "get_virtual_environment_service", lambda _id: fake_service)

    with pytest.raises(HTTPException) as error:
        routes_virtual_environment.confirm_sequence_action(
            SequenceActionConfirmationRequest(action_id="action-stale", session_id="session-1", confirmed=True),
            current_user={"_id": str(ObjectId())},
        )

    assert error.value.status_code == 409
    clear_pending.assert_called_once()
    fake_service.execute_action.assert_not_called()
