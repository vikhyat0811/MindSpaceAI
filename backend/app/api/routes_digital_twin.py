
"""Digital Twin API routes."""

from uuid import uuid4

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, HTTPException

from app.agent.tools import ToolRegistry
from app.database.connection import get_database
from app.database.repositories.digital_twin import (
    get_digital_twin_for_user,
    update_device_state_for_user,
)
from app.database.repositories.logs import create_log
from app.digital_twin.service import digital_twin_service
from app.schemas.actions import ActionRequest, ActionResponse, ActionType
from app.schemas.digital_twin import (
    DigitalTwinState,
    EnvironmentState,
    DeviceState,
)

router = APIRouter(prefix="/digital-twin", tags=["Digital Twin"])


def _state_response() -> DigitalTwinState:
    """Return the current in-memory Digital Twin state."""
    state = digital_twin_service.get_state()
    environment = state.environment

    devices = [
        DeviceState(
            device_id=device.device_id,
            name=device.name,
            device_type=device.device_type,
            state=device.state,
            properties={
                "speed": device.speed,
                "position": device.position,
                "available_actions": device.available_actions,
            },
        )
        for device in environment.devices.values()
    ]

    return DigitalTwinState(
        twin_id=environment.environment_id,
        user_id=None,
        environment=EnvironmentState(
            environment_id=environment.environment_id,
            name=environment.name,
            devices=devices,
            metadata={
                "user_position": environment.user_position,
                "user_orientation": environment.user_orientation,
                "detected_objects": environment.detected_objects,
                "last_updated": state.last_updated,
            },
        ),
        version=state.version,
    )


@router.get("", response_model=DigitalTwinState)
def get_digital_twin():
    """Return the current structured Digital Twin state."""
    return _state_response()


@router.get("/devices/{device_id}", response_model=DeviceState)
def get_device(device_id: str):
    """Return one device from the current in-memory Digital Twin."""
    device = digital_twin_service.twin.get_device(device_id)

    if device is None:
        raise HTTPException(
            status_code=404,
            detail="Unknown device.",
        )

    return DeviceState(
        device_id=device.device_id,
        name=device.name,
        device_type=device.device_type,
        state=device.state,
        properties={
            "speed": device.speed,
            "position": device.position,
            "available_actions": device.available_actions,
        },
    )


@router.post("/actions", response_model=ActionResponse)
def execute_digital_twin_action(request: ActionRequest):
    """Execute a confirmed, validated action and persist its outcome."""

    # 1. Confirmation and request validation.
    if not request.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Action must be confirmed.",
        )

    if request.action_type not in {
        ActionType.TURN_ON,
        ActionType.TURN_OFF,
    }:
        raise HTTPException(
            status_code=400,
            detail="This API currently supports TURN_ON and TURN_OFF only.",
        )

    if not request.user_id or not request.session_id:
        raise HTTPException(
            status_code=400,
            detail="user_id and session_id are required.",
        )

    if not request.intent_event_id:
        raise HTTPException(
            status_code=400,
            detail="intent_event_id is required.",
        )

    # 2. Validate MongoDB identifiers.
    try:
        user_oid = ObjectId(request.user_id)
        session_oid = ObjectId(request.session_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=422,
            detail="Invalid user_id or session_id.",
        )

    db = get_database()

    # 3. Verify that the user and session exist and are associated.
    user = db["users"].find_one({"_id": user_oid})

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found.",
        )

    session = db["sessions"].find_one({
        "_id": session_oid,
        "userId": user_oid,
    })

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found for this user.",
        )

    if session.get("status") != "active":
        raise HTTPException(
            status_code=409,
            detail="Actions are allowed only for an active session.",
        )

    # 4. Retrieve the persisted EEG event belonging to this user/session.
    event = db["analysis_results"].find_one({
        "userId": user_oid,
        "sessionId": session_oid,
        "extractedFeatures.event_id": request.intent_event_id,
    })

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Persisted EEG event not found for this user and session.",
        )

    intent = event.get("predictedIntention")

    if not intent or intent == "NO INTENT":
        raise HTTPException(
            status_code=409,
            detail="The saved EEG event does not authorize an action.",
        )

    # 5. Verify the action against this user's explicit configuration.
    preferences = user.get("preferences") or {}
    agentic_preferences = preferences.get("agentic_ai") or {}
    intent_to_action = agentic_preferences.get("intent_to_action") or {}

    if not isinstance(intent_to_action, dict):
        raise HTTPException(
            status_code=409,
            detail="The user's intent-to-action configuration is invalid.",
        )

    configured_mapping = intent_to_action.get(intent)

    mapped_target = None

    if isinstance(configured_mapping, str):
        tool_name = configured_mapping.strip().upper()
    elif isinstance(configured_mapping, dict):
        tool_name = str(
            configured_mapping.get("tool")
            or configured_mapping.get("action")
            or ""
        ).strip().upper()

        mapped_target = (
            configured_mapping.get("target_device_id")
            or configured_mapping.get("device_id")
        )
    else:
        raise HTTPException(
            status_code=409,
            detail=f"No valid action mapping exists for intent '{intent}'.",
        )

    tool = ToolRegistry().get(tool_name)

    if tool is None:
        raise HTTPException(
            status_code=409,
            detail=f"Action tool '{tool_name}' is not registered.",
        )

    if tool.execution_action != request.action_type.value:
        raise HTTPException(
            status_code=409,
            detail="The requested action does not match the configured intent mapping.",
        )

    if mapped_target and mapped_target != request.device_id:
        raise HTTPException(
            status_code=409,
            detail="The requested device does not match the configured target.",
        )

    # 6. Read this user's Digital Twin from MongoDB.
    twin_document = get_digital_twin_for_user(request.user_id)

    if not twin_document:
        raise HTTPException(
            status_code=404,
            detail="Digital Twin not found for this user.",
        )

    object_states = twin_document.get("objectStates") or {}
    stored_device = object_states.get(request.device_id)

    if not stored_device:
        raise HTTPException(
            status_code=404,
            detail="Device not found in this user's Digital Twin.",
        )

    stored_state = str(
        stored_device.get("state", "")
    ).upper()

    stored_type = str(
        stored_device.get("deviceType")
        or stored_device.get("device_type")
        or stored_device.get("type")
        or ""
    ).lower()

    if stored_state not in {"ON", "OFF"}:
        raise HTTPException(
            status_code=409,
            detail="Stored device state is invalid.",
        )

    available_actions = {
        str(action).upper()
        for action in (
            stored_device.get("availableActions")
            or stored_device.get("available_actions")
            or []
        )
    }

    if request.action_type.value not in available_actions:
        raise HTTPException(
            status_code=400,
            detail="The requested action is not supported by the stored device.",
        )

    if stored_type not in {
        item.lower() for item in tool.target_types
    }:
        raise HTTPException(
            status_code=409,
            detail="The configured action is incompatible with this device type.",
        )

    # 7. Ensure the in-memory executor contains the same device.
    memory_device = digital_twin_service.twin.get_device(
        request.device_id
    )

    if memory_device is None:
        raise HTTPException(
            status_code=409,
            detail="The device is unavailable in the execution environment.",
        )

    if memory_device.device_type.lower() != stored_type:
        raise HTTPException(
            status_code=409,
            detail="In-memory and MongoDB device types do not match.",
        )

    if request.action_type.value not in {
        str(action).upper()
        for action in memory_device.available_actions
    }:
        raise HTTPException(
            status_code=400,
            detail="The execution environment does not support this action.",
        )

    # Do not execute an unnecessary repeated state change.
    desired_state = (
        "ON"
        if request.action_type == ActionType.TURN_ON
        else "OFF"
    )

    if stored_state == desired_state:
        raise HTTPException(
            status_code=409,
            detail=f"Device is already in state '{desired_state}'.",
        )

    # Synchronize the in-memory device with the saved user's state.
    if memory_device.state.upper() != stored_state:
        digital_twin_service.twin.apply_successful_device_state(
            request.device_id,
            stored_state,
        )

    action_id = request.action_id or f"dt-{uuid4().hex[:12]}"
    device_name = (
        stored_device.get("name")
        or request.device_name
        or request.device_id
    )

    # 8. Execute only after all validation and confirmation checks.
    result = digital_twin_service.execute_action(
        action=request.action_type.value,
        target=request.device_id,
    )

    if not result.success:
        try:
            create_log(
                user_id=request.user_id,
                session_id=request.session_id,
                action_type=request.action_type.value,
                device_name=device_name,
                trigger=request.intent_event_id,
                status="failed",
            )
        except Exception as exc:
            raise HTTPException(
                status_code=503,
                detail=f"Action failed and its failure log could not be saved: {exc}",
            ) from exc

        return ActionResponse(
            action_id=action_id,
            success=False,
            device_id=request.device_id,
            action_type=request.action_type,
            message=result.message,
            new_state=stored_state,
        )

    new_state = (
        result.device_state.get("state")
        if result.device_state
        else None
    )

    if new_state != desired_state:
        raise HTTPException(
            status_code=503,
            detail=(
                "The executor returned an unexpected state. "
                "Verify the virtual environment before retrying."
            ),
        )

    # 9. Persist only the device that actually changed.
    try:
        updated = update_device_state_for_user(
            user_id=request.user_id,
            device_id=request.device_id,
            state=new_state,
        )

        if not updated:
            raise RuntimeError(
                "MongoDB did not match the requested device state record."
            )

    except Exception as exc:
        # The in-memory action already occurred. Restore its previous
        # state to avoid leaving it inconsistent with MongoDB.
        try:
            digital_twin_service.twin.apply_successful_device_state(
                request.device_id,
                stored_state,
            )
        except Exception:
            pass

        try:
            create_log(
                user_id=request.user_id,
                session_id=request.session_id,
                action_type=request.action_type.value,
                device_name=device_name,
                trigger=request.intent_event_id,
                status="failed",
            )
        except Exception as log_exc:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Action executed in memory, but state persistence "
                    f"and failure logging could not be confirmed: {exc}; {log_exc}"
                ),
            ) from log_exc

        raise HTTPException(
            status_code=503,
            detail=(
                "Action executed in memory, but its MongoDB state update "
                f"failed. Verify the database before retrying: {exc}"
            ),
        ) from exc

    # 10. Save the success log after the state update is acknowledged.
    try:
        create_log(
            user_id=request.user_id,
            session_id=request.session_id,
            action_type=request.action_type.value,
            device_name=device_name,
            trigger=request.intent_event_id,
            status="success",
        )
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "The device state was updated, but the success log "
                f"could not be saved: {exc}"
            ),
        ) from exc

    # 11. Report the actual resulting state.
    return ActionResponse(
        action_id=action_id,
        success=True,
        device_id=request.device_id,
        action_type=request.action_type,
        message=result.message,
        new_state=new_state,
    )
