"""Authenticated, MongoDB-backed Digital Twin API routes."""

from uuid import uuid4

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query

from app.agent.tools import ToolRegistry
from app.core.auth import get_current_user
from app.database.connection import get_database
from app.database.repositories.digital_twin import (
    get_digital_twin_for_user,
)
from app.database.repositories.sessions import get_session_for_user
from app.schemas.actions import ActionRequest, ActionResponse, ActionType
from app.schemas.digital_twin import DigitalTwinState, EnvironmentState, DeviceState
from app.virtual_environment.service import get_virtual_environment_service


router = APIRouter(prefix="/digital-twin", tags=["Digital Twin"])


def _state_response(user_id: str, room_id: str = "room_default") -> DigitalTwinState:
    document = get_digital_twin_for_user(user_id, room_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Digital Twin not found.")
    object_states = document.get("objectStates") or {}
    devices = []
    for device_id, saved in object_states.items():
        devices.append(DeviceState(
            device_id=device_id,
            name=saved.get("name") or device_id,
            device_type=saved.get("deviceType") or saved.get("device_type") or "unknown",
            state=saved.get("state") or "OFF",
            properties={
                "speed": saved.get("speed"),
                "position": saved.get("position"),
                **(saved.get("properties") or {}),
                "available_actions": saved.get("availableActions") or saved.get("available_actions") or [],
            },
            property_options=saved.get("propertyOptions") or ({"speed": ["1", "2", "3"]} if saved.get("speed") is not None else {}),
            property_labels=saved.get("propertyLabels") or ({"speed": "Speed"} if saved.get("speed") is not None else {}),
        ))

    return DigitalTwinState(
        twin_id=str(document["_id"]),
        user_id=user_id,
        environment=EnvironmentState(
            environment_id=document.get("environmentId", "env-001"),
            name=document.get("environmentName", "MindSpaceAI Demo Room"),
            devices=devices,
            metadata={
                "detected_objects": document.get("detectedObjects", []),
                "last_updated": document.get("lastUpdated"),
            },
        ),
        version=int(document.get("version", 1)),
        room_id=document.get("roomId", room_id),
    )


@router.get("", response_model=DigitalTwinState)
def get_digital_twin(room_id: str = Query(default="room_default"), current_user=Depends(get_current_user)):
    try:
        return _state_response(str(current_user["_id"]), room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc


@router.get("/devices/{device_id}", response_model=DeviceState)
def get_device(device_id: str, room_id: str = Query(default="room_default"), current_user=Depends(get_current_user)):
    twin = _state_response(str(current_user["_id"]), room_id)
    device = next((item for item in twin.environment.devices if item.device_id == device_id), None)
    if device is None:
        raise HTTPException(status_code=404, detail="Unknown device.")
    return device


@router.post("/actions", response_model=ActionResponse)
def execute_digital_twin_action(
    request: ActionRequest,
    current_user=Depends(get_current_user),
):
    if not request.confirmed:
        raise HTTPException(status_code=400, detail="Action must be confirmed.")
    if request.action_type not in {ActionType.TURN_ON, ActionType.TURN_OFF}:
        raise HTTPException(status_code=400, detail="Only TURN_ON and TURN_OFF are supported.")

    user_id = str(current_user["_id"])
    try:
        session = get_session_for_user(request.session_id, user_id, active_only=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id.") from exc
    if session is None:
        raise HTTPException(status_code=404, detail="Active session not found.")

    try:
        user_object_id = ObjectId(user_id)
        session_object_id = ObjectId(request.session_id)
    except (InvalidId, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Invalid user or session ID.") from exc

    event = get_database()["analysis_results"].find_one({
        "userId": user_object_id,
        "sessionId": session_object_id,
        "extractedFeatures.event_id": request.intent_event_id,
    })
    if event is None:
        raise HTTPException(status_code=404, detail="Intent event not found for this session.")

    intent = event.get("predictedIntention")
    if intent not in {"LEFT", "RIGHT"}:
        raise HTTPException(status_code=409, detail="The intent event does not authorize an action.")

    from app.database.repositories.digital_twin import get_or_create_digital_twin_for_user
    try:
        room = get_or_create_digital_twin_for_user(user_id, request.room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc
    intent_to_action = room.get("intentActionMappings") or {}
    configured_mapping = intent_to_action.get(intent) if isinstance(intent_to_action, dict) else None
    mapped_target = None
    if isinstance(configured_mapping, str):
        tool_name = configured_mapping.strip().upper()
    elif isinstance(configured_mapping, dict):
        tool_name = str(configured_mapping.get("tool") or configured_mapping.get("action") or "").strip().upper()
        mapped_target = configured_mapping.get("target_device_id") or configured_mapping.get("device_id")
    else:
        raise HTTPException(status_code=409, detail=f"No valid action mapping exists for intent '{intent}'.")

    tool = ToolRegistry().get(tool_name)
    if tool is None:
        raise HTTPException(status_code=409, detail=f"Action tool '{tool_name}' is not registered.")
    if tool.execution_action != request.action_type.value:
        raise HTTPException(status_code=409, detail="Requested action does not match the user's intent mapping.")
    if mapped_target and mapped_target != request.device_id:
        raise HTTPException(status_code=409, detail="Requested device does not match the configured target.")

    virtual_environment = get_virtual_environment_service(user_id, request.room_id)
    virtual_object = virtual_environment.get_state().objects.get(request.device_id)
    if virtual_object is None:
        raise HTTPException(status_code=404, detail="Device not found in this user's environment.")
    if request.action_type.value not in virtual_object.available_actions:
        raise HTTPException(status_code=409, detail="Action tool is incompatible with this device type.")

    try:
        result = virtual_environment.execute_action(
            action=request.action_type.value,
            target=request.device_id,
            session_id=request.session_id,
            trigger=request.intent_event_id,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc).strip("'")) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Action execution or persistence failed.") from exc

    object_state = result.get("object_state") or {}

    return ActionResponse(
        action_id=request.action_id or f"dt-{uuid4().hex[:12]}",
        success=True,
        device_id=request.device_id,
        action_type=request.action_type,
        message=result.get("message") or "Action executed successfully.",
        new_state=object_state.get("state"),
    )
