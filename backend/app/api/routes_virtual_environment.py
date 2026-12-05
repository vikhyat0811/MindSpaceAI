"""Authenticated Virtual Environment routes backed by the Digital Twin."""

import re
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.auth import get_current_user
from app.database.repositories.digital_twin import (
    add_device_for_user,
    add_devices_for_user,
    claim_pending_sequence_action,
    clear_pending_sequence_action,
    clear_selected_device_for_user,
    get_or_create_digital_twin_for_user,
    remove_device_for_user,
    set_selected_device_for_user,
    save_room_intent_workflow,
    save_room_intent_action_mappings,
)
from app.database.repositories.sessions import get_session_for_user
from app.schemas.workflow import SequenceActionConfirmationRequest, SequenceActionExecutionResponse
from app.virtual_environment.service import get_virtual_environment_service


router = APIRouter(prefix="/virtual-environment", tags=["Virtual Environment"])


def _room_call(function, *args, room_id: str):
    return function(*args) if room_id == "room_default" else function(*args, room_id)


def _room_service(user_id: str, room_id: str):
    return get_virtual_environment_service(user_id) if room_id == "room_default" else get_virtual_environment_service(user_id, room_id)

DEVICE_CATALOG = {
    "lamp": {"name": "Lamp", "actions": ["TURN_ON", "TURN_OFF"]},
    "fan": {"name": "Fan", "actions": ["TURN_ON", "TURN_OFF"]},
    "tv": {"name": "TV", "actions": ["TURN_ON", "TURN_OFF"]},
}


class AdditionalDeviceState(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=40)
    options: list[str] = Field(..., min_length=2, max_length=32)
    initial_value: str = Field(..., min_length=1, max_length=40)

    @model_validator(mode="after")
    def validate_values(self):
        self.name = self.name.strip()
        self.options = [value.strip() for value in self.options]
        if not self.name or any(not value for value in self.options):
            raise ValueError("Setting names and values cannot be blank.")
        if any(":" in value for value in self.options):
            raise ValueError("Setting values cannot contain a colon.")
        if len({value.casefold() for value in self.options}) != len(self.options):
            raise ValueError("Setting values must be unique.")
        self.initial_value = self.initial_value.strip()
        if self.initial_value not in self.options:
            raise ValueError("The initial setting value must be one of its options.")
        return self


class DeviceCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    device_type: str = Field(..., min_length=1, max_length=40, pattern=r"^[a-zA-Z][a-zA-Z0-9 _-]*$")
    name: str | None = Field(default=None, min_length=1, max_length=60)
    additional_states: list[AdditionalDeviceState] = Field(default_factory=list, max_length=12)

    @model_validator(mode="after")
    def validate_additional_state_names(self):
        keys = [_property_key(state.name) for state in self.additional_states]
        if len(keys) != len(set(keys)):
            raise ValueError("Additional setting names must be unique.")
        return self


class RoomDeviceImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    devices: list[DeviceCreateRequest] = Field(..., min_length=1)


class DeviceCatalogItem(BaseModel):
    device_type: str
    name: str
    available_actions: list[str]


def _property_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def _new_device_state(request: DeviceCreateRequest, device_type: str, display_type: str, index: int) -> dict:
    properties = {}
    property_options = {}
    property_labels = {}
    for state in request.additional_states:
        key = _property_key(state.name)
        if not key or key in {"state", "available_actions", "property_options", "property_labels"}:
            raise HTTPException(status_code=422, detail=f"Invalid additional setting name: {state.name}.")
        properties[key] = state.initial_value
        property_options[key] = list(state.options)
        property_labels[key] = state.name.strip()
    actions = ["TURN_ON", "TURN_OFF"]
    if properties:
        actions.append("SET_PROPERTY")
    clean_name = request.name.strip() if request.name and request.name.strip() else f"{display_type} {index + 1}"
    return {
        "name": clean_name,
        "deviceType": device_type,
        "state": "OFF",
        "position": [1.0 + (index % 2) * 1.2, 1.0 + (index // 2) * 1.2],
        "availableActions": actions,
        "properties": properties,
        "propertyOptions": property_options,
        "propertyLabels": property_labels,
    }


@router.get("/device-catalog", response_model=list[DeviceCatalogItem])
def get_device_catalog(current_user=Depends(get_current_user)):
    return [
        DeviceCatalogItem(
            device_type=device_type,
            name=template["name"],
            available_actions=template["actions"],
        )
        for device_type, template in DEVICE_CATALOG.items()
    ]


@router.post("/devices")
def add_virtual_device(request: DeviceCreateRequest, current_user=Depends(get_current_user), room_id: str = "room_default"):
    user_id = str(current_user["_id"])
    try:
        twin = _room_call(get_or_create_digital_twin_for_user, user_id, room_id=room_id)
        current_devices = twin.get("objectStates") or {}
        device_type = re.sub(r"[^a-z0-9]+", "_", request.device_type.strip().lower()).strip("_")
        if not device_type:
            raise HTTPException(status_code=422, detail="Device type must contain letters or numbers.")
        template = DEVICE_CATALOG.get(device_type)
        display_type = template["name"] if template else " ".join(
            word.capitalize() for word in device_type.split("_")
        )
        device_id = f"{device_type}_{uuid4().hex[:12]}"
        index = len(current_devices)
        device = _new_device_state(request, device_type, display_type, index)
        if not _room_call(add_device_for_user, user_id, device_id, device, room_id=room_id):
            raise HTTPException(status_code=409, detail="Unable to add the device; refresh and try again.")
        return {"device_id": device_id, **device}
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to add the virtual device.") from exc


@router.post("/devices/import")
def import_reviewed_room_devices(
    request: RoomDeviceImportRequest,
    current_user=Depends(get_current_user),
    room_id: str = "room_default",
):
    user_id = str(current_user["_id"])
    try:
        twin = _room_call(get_or_create_digital_twin_for_user, user_id, room_id=room_id)
        existing = twin.get("objectStates") or {}
        new_devices = {}
        response_devices = []
        start_index = len(existing)
        for offset, requested in enumerate(request.devices):
            device_type = re.sub(r"[^a-z0-9]+", "_", requested.device_type.strip().lower()).strip("_")
            if not device_type:
                raise HTTPException(status_code=422, detail="Device type must contain letters or numbers.")
            template = DEVICE_CATALOG.get(device_type)
            display_type = template["name"] if template else " ".join(part.capitalize() for part in device_type.split("_"))
            device_id = f"{device_type}_{uuid4().hex[:12]}"
            position_index = start_index + offset
            device = _new_device_state(requested, device_type, display_type, position_index)
            new_devices[device_id] = device
            response_devices.append({"device_id": device_id, **device})
        if not add_devices_for_user(user_id, new_devices, room_id):
            raise HTTPException(status_code=409, detail="Room changed while importing devices. Refresh and try again.")
        return {"room_id": room_id, "imported_count": len(response_devices), "devices": response_devices}
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found or device details are invalid.") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to import reviewed devices.") from exc


@router.delete("/devices/{device_id}", status_code=204)
def remove_virtual_device(
    device_id: str = Path(..., pattern=r"^[a-z0-9][a-z0-9_-]{0,99}$"),
    current_user=Depends(get_current_user),
    room_id: str = "room_default",
):
    user_id = str(current_user["_id"])
    try:
        twin = _room_call(get_or_create_digital_twin_for_user, user_id, room_id=room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    if not _room_call(remove_device_for_user, user_id, device_id, room_id=room_id):
        raise HTTPException(status_code=404, detail="Virtual device not found.")
    pending_action = twin.get("pendingSequenceAction") or {}
    if twin.get("selectedDeviceId") == device_id or pending_action.get("device_id") == device_id:
        _room_call(set_selected_device_for_user, user_id, None, room_id=room_id)

    # Remove legacy LEFT/RIGHT action preferences that point at the deleted device.
    room_mappings = twin.get("intentActionMappings") or {}
    kept_mappings = {key: value for key, value in room_mappings.items()
                     if not isinstance(value, dict) or value.get("target_device_id", value.get("device_id")) != device_id}
    workflow = twin.get("intentWorkflow") or {}
    selection_mappings = {
        sequence: target
        for sequence, target in (workflow.get("device_selection") or {}).items()
        if target != device_id
    }
    action_mappings = dict(workflow.get("device_actions") or {})
    action_mappings.pop(device_id, None)
    workflow_changed = (
        len(selection_mappings) != len(workflow.get("device_selection") or {})
        or len(action_mappings) != len(workflow.get("device_actions") or {})
    )
    if len(kept_mappings) != len(room_mappings) or workflow_changed:
        save_room_intent_action_mappings(user_id, room_id, kept_mappings)
        save_room_intent_workflow(user_id, room_id, {
            **workflow, "device_selection": selection_mappings, "device_actions": action_mappings,
        })


class VirtualActionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action: Literal["TURN_ON", "TURN_OFF", "SET_SPEED", "SET_PROPERTY"]
    target: str = Field(..., min_length=1, max_length=100)
    session_id: str = Field(..., min_length=1)
    confirmed: bool = False
    value: int | None = Field(default=None, ge=1, le=3)
    property_name: str | None = Field(default=None, min_length=1, max_length=40)
    property_value: str | None = Field(default=None, min_length=1, max_length=40)
    room_id: str = Field(default="room_default", min_length=1, max_length=100)


@router.get("")
def get_virtual_environment(current_user=Depends(get_current_user), room_id: str = "room_default"):
    service = _room_service(str(current_user["_id"]), room_id)
    try:
        return service.get_state()
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to load the Virtual Environment.") from exc


@router.post("/selection/clear")
def clear_virtual_environment_selection(
    current_user=Depends(get_current_user),
    room_id: str = "room_default",
):
    """Clear the selected device when the user closes the room."""
    user_id = str(current_user["_id"])
    try:
        twin = _room_call(get_or_create_digital_twin_for_user, user_id, room_id=room_id)
        had_selection = twin.get("selectedDeviceId") is not None
        pending_action = twin.get("pendingSequenceAction") or {}
        if pending_action.get("status") == "EXECUTING":
            raise HTTPException(status_code=409, detail="A mapped task is still executing. Wait for it to finish, then close the room.")
        had_pending_action = bool(pending_action)
        if not had_selection and not had_pending_action:
            return {"cleared": False, "pending_action_cancelled": False}
        if not clear_selected_device_for_user(
            user_id,
            room_id=room_id,
            expected_version=twin.get("version"),
        ):
            raise HTTPException(status_code=409, detail="The room changed while its selection was being cleared. Try again.")
        return {
            "cleared": had_selection,
            "pending_action_cancelled": had_pending_action,
        }
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to clear the room selection.") from exc


@router.get("/objects/{object_id}")
def get_virtual_object(object_id: str, current_user=Depends(get_current_user), room_id: str = "room_default"):
    service = _room_service(str(current_user["_id"]), room_id)
    try:
        obj = service.get_state().objects.get(object_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to load the virtual object.") from exc
    if obj is None:
        raise HTTPException(status_code=404, detail="Unknown virtual object.")
    return obj


@router.post("/actions")
def execute_virtual_action(
    request: VirtualActionRequest,
    current_user=Depends(get_current_user),
):
    if not request.confirmed:
        raise HTTPException(status_code=400, detail="Virtual action must be confirmed.")

    user_id = str(current_user["_id"])
    try:
        session = get_session_for_user(request.session_id, user_id, active_only=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id.") from exc
    if session is None:
        raise HTTPException(status_code=404, detail="Active session not found.")

    service = _room_service(user_id, request.room_id)
    try:
        return service.execute_action(
            action=request.action,
            target=request.target,
            session_id=request.session_id,
            value=request.value,
            property_name=request.property_name,
            property_value=request.property_value,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'")) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Virtual action execution or persistence failed.") from exc


@router.post("/actions/confirm-sequence", response_model=SequenceActionExecutionResponse)
def confirm_sequence_action(
    request: SequenceActionConfirmationRequest,
    current_user=Depends(get_current_user),
):
    if not request.confirmed:
        raise HTTPException(status_code=400, detail="Sequence action must be explicitly confirmed.")
    user_id = str(current_user["_id"])
    try:
        session = get_session_for_user(request.session_id, user_id, active_only=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id.") from exc
    if session is None:
        raise HTTPException(status_code=404, detail="Active session not found.")

    try:
        claimed_twin = _room_call(claim_pending_sequence_action, user_id, request.action_id, room_id=request.room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    pending = (claimed_twin or {}).get("pendingSequenceAction")
    if pending is None:
        raise HTTPException(status_code=409, detail="This sequence action is missing, expired, or already being handled.")
    if pending.get("session_id") != request.session_id:
        _room_call(clear_pending_sequence_action, user_id, request.action_id, room_id=request.room_id)
        raise HTTPException(status_code=409, detail="The pending sequence action belongs to a different session.")
    decision_version = pending.get("twin_version")
    if decision_version is not None and (
        not isinstance(decision_version, int)
        or isinstance(decision_version, bool)
        or claimed_twin.get("version") != decision_version + 1
    ):
        _room_call(clear_pending_sequence_action, user_id, request.action_id, room_id=request.room_id)
        raise HTTPException(status_code=409, detail="The room changed after this action was proposed. Reload the room and request a new action.")

    try:
        result = _room_service(user_id, request.room_id).execute_action(
            action=pending["action_type"],
            target=pending["device_id"],
            session_id=request.session_id,
            trigger=f"eeg_sequence:{request.action_id}",
            value=pending.get("value"),
            property_name=pending.get("property_name"),
            property_value=pending.get("property_value"),
        )
        object_state = result.get("object_state") or {}
        return SequenceActionExecutionResponse(
            success=True,
            action_id=request.action_id,
            device_id=pending["device_id"],
            action_type=pending["action_type"],
            message=result.get("message") or "Virtual action executed.",
            new_state=object_state.get("state"),
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'")) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Sequence action execution or persistence failed.") from exc
    finally:
        _room_call(clear_pending_sequence_action, user_id, request.action_id, room_id=request.room_id)
