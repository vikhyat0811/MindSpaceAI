"""Virtual Environment API routes."""

from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.virtual_environment.service import virtual_environment_service

router = APIRouter(prefix="/virtual-environment", tags=["Virtual Environment"])


class VirtualActionRequest(BaseModel):
    """Action request for the software-only simulated environment."""

    model_config = ConfigDict(extra="forbid")

    action: str
    target: str
    value: int | float | str | bool | None = None


@router.get("")
def get_virtual_environment() -> Any:
    """Return the current simulated environment state."""
    return virtual_environment_service.get_state()


@router.get("/objects/{object_id}")
def get_virtual_object(object_id: str) -> Any:
    """Return one simulated object."""
    obj = virtual_environment_service.environment.get_object(object_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Unknown virtual object.")
    return obj


@router.post("/actions")
def execute_virtual_action(request: VirtualActionRequest) -> dict:
    """Execute one supported software-only virtual action."""
    result = virtual_environment_service.execute_action(
        action=request.action,
        target=request.target,
        value=request.value,
    )
    return result
