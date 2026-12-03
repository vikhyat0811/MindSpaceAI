"""Authenticated session and history endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.auth import get_current_user
from app.database.connection import check_connection
from app.database.repositories.analysis import get_analysis_for_session
from app.database.repositories.digital_twin import get_digital_twin_for_user
from app.database.repositories.eeg import get_eeg_records_for_user
from app.database.repositories.logs import get_logs_for_session
from app.database.repositories.sessions import (
    create_session,
    get_session_by_public_id,
    get_session_for_user,
    get_sessions_for_user,
)


router = APIRouter(prefix="/database", tags=["Database"])


class SessionCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    session_id: str = Field(..., min_length=1, max_length=128)


def _require_current_user(user_id: str, current_user: dict) -> str:
    authenticated_id = str(current_user["_id"])
    if user_id != authenticated_id:
        raise HTTPException(status_code=404, detail="Resource not found.")
    return authenticated_id


@router.get("/health")
def database_health():
    return check_connection()


@router.post("/sessions")
def create_database_session(
    request: SessionCreateRequest,
    current_user=Depends(get_current_user),
):
    try:
        return create_session(str(current_user["_id"]), request.session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to create session.") from exc


@router.get("/sessions/by-public-id/{session_id}")
def get_database_session_by_public_id(
    session_id: str,
    current_user=Depends(get_current_user),
):
    result = get_session_by_public_id(session_id)
    if result is None or result.get("userId") != str(current_user["_id"]):
        raise HTTPException(status_code=404, detail="Session not found.")
    return result


@router.get("/sessions/{session_id}")
def get_database_session(
    session_id: str,
    current_user=Depends(get_current_user),
):
    try:
        result = get_session_for_user(session_id, str(current_user["_id"]))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return result


@router.get("/users/{user_id}/sessions")
def get_user_sessions(user_id: str, current_user=Depends(get_current_user)):
    authenticated_id = _require_current_user(user_id, current_user)
    try:
        return get_sessions_for_user(authenticated_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/users/{user_id}/eeg-records")
def get_user_eeg_records(user_id: str, current_user=Depends(get_current_user)):
    authenticated_id = _require_current_user(user_id, current_user)
    try:
        return get_eeg_records_for_user(authenticated_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/sessions/{session_id}/analysis")
def get_session_analysis(session_id: str, current_user=Depends(get_current_user)):
    try:
        session = get_session_for_user(session_id, str(current_user["_id"]))
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        return get_analysis_for_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/sessions/{session_id}/logs")
def get_session_logs(session_id: str, current_user=Depends(get_current_user)):
    try:
        session = get_session_for_user(session_id, str(current_user["_id"]))
        if session is None:
            raise HTTPException(status_code=404, detail="Session not found.")
        return get_logs_for_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/users/{user_id}/digital-twin")
def get_user_digital_twin(user_id: str, current_user=Depends(get_current_user)):
    authenticated_id = _require_current_user(user_id, current_user)
    try:
        result = get_digital_twin_for_user(authenticated_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Unable to load Digital Twin.") from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Digital Twin not found.")
    return result
