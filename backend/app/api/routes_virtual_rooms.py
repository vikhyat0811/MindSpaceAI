"""Virtual Room collection and per-room Digital Twin summaries."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.auth import get_current_user
from app.database.repositories.digital_twin import (
    create_room_for_user, delete_room_for_user, list_rooms_for_user,
    rename_room_for_user,
)

router = APIRouter(prefix="/virtual-rooms", tags=["Virtual Rooms"])


class RoomCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(..., min_length=1, max_length=80)


def _summary(room: dict) -> dict:
    return {
        "room_id": room["roomId"], "name": room.get("environmentName", "Virtual Room"),
        "environment_id": room.get("environmentId", ""), "twin_id": room.get("_id", ""),
        "device_count": len(room.get("objectStates") or {}),
        "version": int(room.get("version", 1)), "last_updated": room.get("lastUpdated"),
    }


@router.get("")
def get_virtual_rooms(current_user=Depends(get_current_user)):
    try:
        return {"rooms": [_summary(room) for room in list_rooms_for_user(str(current_user["_id"]))]}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to load Virtual Rooms.") from exc


@router.post("", status_code=201)
def create_virtual_room(request: RoomCreateRequest, current_user=Depends(get_current_user)):
    try:
        return _summary(create_room_for_user(str(current_user["_id"]), request.name))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to create Virtual Room.") from exc


@router.patch("/{room_id}")
def rename_virtual_room(room_id: str, request: RoomCreateRequest, current_user=Depends(get_current_user)):
    try:
        room = rename_room_for_user(str(current_user["_id"]), room_id, request.name)
        if room is None:
            raise HTTPException(status_code=404, detail="Virtual Room not found.")
        return _summary(room)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to rename Virtual Room.") from exc


@router.delete("/{room_id}", status_code=204)
def delete_virtual_room(room_id: str, current_user=Depends(get_current_user)):
    try:
        if not delete_room_for_user(str(current_user["_id"]), room_id):
            raise HTTPException(status_code=404, detail="Virtual Room not found.")
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


twins_router = APIRouter(prefix="/digital-twin/rooms", tags=["Digital Twin"])


@twins_router.get("")
def get_room_twins(current_user=Depends(get_current_user)):
    try:
        rooms = list_rooms_for_user(str(current_user["_id"]))
        return {"twins": [_summary(room) for room in rooms]}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to load room Digital Twins.") from exc
