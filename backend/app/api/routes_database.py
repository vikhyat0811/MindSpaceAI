"""Database/session/history API routes.

These routes expose the existing MongoDB repositories without changing the
existing EEG, Temporal Engine, Digital Twin, or Virtual Environment logic.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.database.connection import check_connection, ensure_indexes
from app.database.repositories.analysis import get_analysis_for_session
from app.database.repositories.eeg import get_eeg_records_for_user
from app.database.repositories.logs import get_logs_for_session
from app.database.repositories.sessions import (
    create_session,
    get_session,
    get_session_by_public_id,
    get_sessions_for_user,
)
from app.database.repositories.digital_twin import get_digital_twin_for_user

router = APIRouter(prefix="/database", tags=["Database"])


class SessionCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str
    session_id: str = Field(..., min_length=1)


@router.get("/health")
def database_health():
    """Check MongoDB connectivity without exposing credentials."""
    return check_connection()


@router.post("/indexes")
def initialize_indexes():
    """Ensure all required MongoDB indexes exist."""
    try:
        ensure_indexes()
        return {"success": True, "message": "MongoDB indexes are ready."}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/sessions")
def create_database_session(request: SessionCreateRequest):
    try:
        return create_session(request.user_id, request.session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/sessions/by-public-id/{session_id}")
def get_database_session_by_public_id(session_id: str):
    result = get_session_by_public_id(session_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return result


@router.get("/sessions/{session_id}")
def get_database_session(session_id: str):
    try:
        result = get_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found.")
    return result


@router.get("/users/{user_id}/sessions")
def get_user_sessions(user_id: str):
    try:
        return get_sessions_for_user(user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/users/{user_id}/eeg-records")
def get_user_eeg_records(user_id: str):
    try:
        return get_eeg_records_for_user(user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/sessions/{session_id}/analysis")
def get_session_analysis(session_id: str):
    try:
        return get_analysis_for_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/sessions/{session_id}/logs")
def get_session_logs(session_id: str):
    try:
        return get_logs_for_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/users/{user_id}/digital-twin")
def get_user_digital_twin(user_id: str):
    try:
        result = get_digital_twin_for_user(user_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result is None:
        raise HTTPException(status_code=404, detail="Digital Twin not found.")
    return result
