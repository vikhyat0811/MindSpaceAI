"""Authenticated user profile routes."""

from itertools import count, product
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.agent.tools import ToolRegistry
from app.core.auth import get_current_user
from app.database.repositories.users import get_user_by_id
from app.database.repositories.digital_twin import (
    get_or_create_digital_twin_for_user, save_room_intent_action_mappings,
    save_room_intent_workflow,
)
from app.schemas.intent_workflow import IntentWorkflowMapping


router = APIRouter(prefix="/api/users", tags=["Users"])


class IntentActionMapping(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tool: Literal["TURN_ON", "TURN_OFF"]
    target_device_id: str = Field(..., min_length=1, max_length=100)


class IntentActionPreferencesRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    intent_to_action: dict[str, IntentActionMapping] = Field(..., min_length=1)


def _owned_room(user: dict, room_id: str) -> dict:
    try:
        if room_id == "room_default":
            return get_or_create_digital_twin_for_user(str(user["_id"]))
        return get_or_create_digital_twin_for_user(str(user["_id"]), room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc


@router.get("/me")
def get_current_user_profile(user=Depends(get_current_user)):
    return {"success": True, "user": user}


@router.get("/me/preferences/agentic-ai")
def get_agentic_ai_preferences(user=Depends(get_current_user), room_id: str = "room_default"):
    twin = _owned_room(user, room_id)
    return {"intent_to_action": twin.get("intentActionMappings") or {}}


@router.put("/me/preferences/agentic-ai")
def update_agentic_ai_preferences(
    request: IntentActionPreferencesRequest,
    user=Depends(get_current_user),
    room_id: str = "room_default",
):
    if not set(request.intent_to_action).issubset({"LEFT", "RIGHT"}):
        raise HTTPException(status_code=422, detail="Intent keys must be LEFT or RIGHT.")

    twin = _owned_room(user, room_id)
    devices = twin.get("objectStates") or {}
    registry = ToolRegistry()
    updates = {}
    for intent, mapping in request.intent_to_action.items():
        tool = registry.get(mapping.tool)
        device = devices.get(mapping.target_device_id)
        available_actions = {
            str(action).upper()
            for action in (device or {}).get("availableActions", (device or {}).get("available_actions", []))
        }
        if tool is None or device is None or tool.execution_action not in available_actions:
            raise HTTPException(
                status_code=422,
                detail=f"The {intent} mapping refers to an unsupported action or device.",
            )
        updates[intent] = mapping.model_dump()

    intent_to_action = dict(twin.get("intentActionMappings") or {})
    intent_to_action.update(updates)
    save_room_intent_action_mappings(str(user["_id"]), room_id, intent_to_action)
    return {"intent_to_action": intent_to_action}


def _workflow_preferences(user: dict, room_id: str) -> dict:
    twin = _owned_room(user, room_id)
    return twin.get("intentWorkflow") or IntentWorkflowMapping().model_dump()


def _save_workflow_preferences(user: dict, mapping: IntentWorkflowMapping, room_id: str = "room_default") -> dict:
    twin = _owned_room(user, room_id)
    devices = twin.get("objectStates") or {}
    known_ids = set(devices)

    selection_targets = list(mapping.device_selection.values())
    if len(selection_targets) != len(set(selection_targets)):
        raise HTTPException(status_code=422, detail="Each device must have a unique selection sequence.")
    if any(device_id not in known_ids for device_id in selection_targets):
        raise HTTPException(status_code=422, detail="A device selection mapping refers to an unknown device.")
    if set(selection_targets) != known_ids:
        raise HTTPException(status_code=422, detail="Every room device must have a device-selection sequence.")
    if set(mapping.device_actions) - known_ids:
        raise HTTPException(status_code=422, detail="A task mapping refers to an unknown device.")
    if set(mapping.device_actions) != known_ids:
        raise HTTPException(status_code=422, detail="Every room device must have task mappings.")

    task_sequences = []
    for device_id, action_mappings in mapping.device_actions.items():
        device = devices[device_id]
        device_type = str(device.get("deviceType") or device.get("device_type") or "").lower()
        available = {str(item).upper() for item in device.get("availableActions", device.get("available_actions", []))}
        valid_actions = available & {"TURN_ON", "TURN_OFF"}
        if device_type == "fan" and "SET_SPEED" in available:
            valid_actions.update({"SET_SPEED_1", "SET_SPEED_2", "SET_SPEED_3"})
        property_options = device.get("propertyOptions") or {}
        if isinstance(property_options, dict):
            valid_actions.update(
                f"SET_PROPERTY:{property_name}:{option}"
                for property_name, options in property_options.items()
                if isinstance(options, list)
                for option in options
                if isinstance(property_name, str) and isinstance(option, str)
            )
        if set(action_mappings) - valid_actions:
            raise HTTPException(status_code=422, detail=f"Unsupported task action for device '{device_id}'.")
        if set(action_mappings) != valid_actions:
            raise HTTPException(status_code=422, detail=f"Every supported task on '{device_id}' must be mapped.")
        if len(action_mappings.values()) != len(set(action_mappings.values())):
            raise HTTPException(status_code=422, detail=f"Task sequences must be unique for device '{device_id}'.")
        task_sequences.extend(action_mappings.values())

    if mapping.remove_sequence in task_sequences:
        raise HTTPException(status_code=422, detail="The remove sequence must differ from every task sequence.")

    save_room_intent_workflow(str(user["_id"]), room_id, mapping.model_dump())
    return mapping.model_dump()


@router.get("/me/preferences/intent-workflow", response_model=IntentWorkflowMapping)
def get_intent_workflow_mapping(user=Depends(get_current_user), room_id: str = "room_default"):
    return _workflow_preferences(user, room_id)


@router.put("/me/preferences/intent-workflow", response_model=IntentWorkflowMapping)
def update_intent_workflow_mapping(
    mapping: IntentWorkflowMapping,
    user=Depends(get_current_user),
    room_id: str = "room_default",
):
    return _save_workflow_preferences(user, mapping, room_id)


@router.post("/me/preferences/intent-workflow/auto-map", response_model=IntentWorkflowMapping)
def auto_map_intent_workflow(user=Depends(get_current_user), room_id: str = "room_default"):
    twin = _owned_room(user, room_id)
    devices = twin.get("objectStates") or {}
    def candidate_sequences():
        for length in count(1):
            for items in product(("LEFT", "RIGHT"), repeat=length):
                yield "+".join(items)

    selection_candidates = candidate_sequences()
    selection = {next(selection_candidates): device_id for device_id in devices}
    actions = {}
    used_task_sequences = set()
    for device_id, device in devices.items():
        device_type = str(device.get("deviceType") or device.get("device_type") or "").lower()
        available = {str(item).upper() for item in device.get("availableActions", device.get("available_actions", []))}
        task_actions = {"TURN_ON": "LEFT", "TURN_OFF": "RIGHT"}
        if device_type == "fan" and "SET_SPEED" in available:
            task_actions.update({
                "SET_SPEED_1": "LEFT+LEFT",
                "SET_SPEED_2": "LEFT+RIGHT",
                "SET_SPEED_3": "RIGHT+LEFT",
            })
        used = set(task_actions.values())
        property_options = device.get("propertyOptions") or {}
        for property_name, options in property_options.items():
            for option in options:
                action_code = f"SET_PROPERTY:{property_name}:{option}"
                sequence = next(candidate for candidate in candidate_sequences() if candidate not in used)
                task_actions[action_code] = sequence
                used.add(sequence)
        actions[device_id] = task_actions
        used_task_sequences.update(task_actions.values())

    remove_sequence = next(
        candidate for candidate in candidate_sequences() if candidate not in used_task_sequences
    )

    mapping = IntentWorkflowMapping(
        device_selection=selection,
        device_actions=actions,
        remove_sequence=remove_sequence,
        auto_mapped=True,
    )
    if room_id == "room_default":
        return _save_workflow_preferences(user, mapping)
    return _save_workflow_preferences(user, mapping, room_id)


@router.get("/{user_id}")
def get_user_route(user_id: str, current_user=Depends(get_current_user)):
    if user_id != str(current_user["_id"]):
        raise HTTPException(status_code=404, detail="User not found.")

    try:
        user = get_user_by_id(user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")
    return {"success": True, "user": user}
