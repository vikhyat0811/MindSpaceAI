"""Digital Twin API routes."""

from fastapi import APIRouter, HTTPException

from app.database.repositories.digital_twin import upsert_digital_twin
from app.database.repositories.logs import create_log
from app.digital_twin.service import digital_twin_service
from app.schemas.actions import ActionRequest, ActionResponse, ActionType
from app.schemas.digital_twin import DigitalTwinState, EnvironmentState, DeviceState

router = APIRouter(prefix="/digital-twin", tags=["Digital Twin"])


def _state_response() -> DigitalTwinState:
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


def _persist_state(user_id: str) -> None:
    state = digital_twin_service.get_state()
    environment = state.environment
    object_states = {
        device.device_id: {
            "name": device.name,
            "deviceType": device.device_type,
            "state": device.state,
            "speed": device.speed,
            "position": device.position,
            "availableActions": device.available_actions,
        }
        for device in environment.devices.values()
    }
    upsert_digital_twin(
        user_id=user_id,
        detected_objects=environment.detected_objects,
        object_states=object_states,
    )


@router.get("", response_model=DigitalTwinState)
def get_digital_twin():
    """Return the current structured Digital Twin state."""
    return _state_response()


@router.get("/devices/{device_id}", response_model=DeviceState)
def get_device(device_id: str):
    """Return one device from the current Digital Twin."""
    device = digital_twin_service.twin.get_device(device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Unknown device.")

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
    """Execute a confirmed supported Digital Twin action and persist it when context is supplied."""
    if not request.confirmed:
        raise HTTPException(status_code=400, detail="Action must be confirmed.")

    if request.action_type not in {ActionType.TURN_ON, ActionType.TURN_OFF}:
        raise HTTPException(status_code=400, detail="Current API contract supports TURN_ON and TURN_OFF only.")

    result = digital_twin_service.execute_action(
        action=request.action_type.value,
        target=request.device_id,
    )

    action_id = request.action_id or f"dt-{request.device_id}-{request.action_type.value}"

    if result.success and request.user_id:
        try:
            _persist_state(request.user_id)
            if request.session_id:
                create_log(
                    user_id=request.user_id,
                    session_id=request.session_id,
                    action_type=request.action_type.value,
                    device_name=request.device_name or request.device_id,
                    trigger=request.intent_event_id,
                    status="success",
                )
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Digital Twin persistence failed: {exc}") from exc

    return ActionResponse(
        action_id=action_id,
        success=result.success,
        device_id=request.device_id,
        action_type=request.action_type,
        message=result.message,
        new_state=result.device_state.get("state") if result.device_state else None,
    )
