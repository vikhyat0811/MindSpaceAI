"""Authenticated, non-persistent computer-vision room analysis endpoint."""

import os
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from starlette.concurrency import run_in_threadpool

from app.core.auth import get_current_user
from app.database.repositories.digital_twin import get_or_create_digital_twin_for_user
from app.cv.room_analyzer import analyze_room_video

router = APIRouter(prefix="/digital-twin", tags=["Room Analysis"])

MAX_ROOM_VIDEO_BYTES = 100 * 1024 * 1024
ALLOWED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm"}


@router.post("/analyze-room")
async def analyze_room(
    request: Request,
    file_name: str = Query(..., min_length=1, max_length=255),
    room_id: str = Query(default="room_default", min_length=1, max_length=100),
    current_user=Depends(get_current_user),
):
    extension = Path(file_name).suffix.casefold()
    if extension not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(status_code=415, detail="Choose an MP4, MOV, M4V, AVI, MKV, or WebM video.")
    try:
        get_or_create_digital_twin_for_user(str(current_user["_id"]), room_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Virtual Room not found.") from exc

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=extension, delete=False) as temp_file:
            temp_path = temp_file.name
            size = 0
            async for chunk in request.stream():
                size += len(chunk)
                if size > MAX_ROOM_VIDEO_BYTES:
                    raise HTTPException(status_code=413, detail="Room video must be 100 MiB or smaller.")
                temp_file.write(chunk)
        if size == 0:
            raise HTTPException(status_code=422, detail="The selected video is empty.")
        try:
            result = await run_in_threadpool(analyze_room_video, temp_path)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except RuntimeError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        return {"room_id": room_id, **result}
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)
