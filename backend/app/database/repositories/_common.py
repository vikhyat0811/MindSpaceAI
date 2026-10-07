"""Small helpers shared by MongoDB repositories."""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_object_id(value: Any) -> ObjectId:
    """Convert a value to ObjectId or raise ValueError for an invalid id."""
    if isinstance(value, ObjectId):
        return value
    try:
        return ObjectId(str(value))
    except Exception as exc:
        raise ValueError(f"Invalid MongoDB ObjectId: {value}") from exc


def serialize_document(document: Any):
    """Recursively convert MongoDB ObjectId/datetime values to JSON-friendly values."""
    if isinstance(document, ObjectId):
        return str(document)
    if isinstance(document, datetime):
        return document.isoformat()
    if isinstance(document, list):
        return [serialize_document(item) for item in document]
    if isinstance(document, dict):
        return {key: serialize_document(value) for key, value in document.items()}
    return document
