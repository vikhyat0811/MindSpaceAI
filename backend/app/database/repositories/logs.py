"""Repository for application logs."""

from typing import Optional

from ..connection import get_database
from ..models.application_log import COLLECTION
from ._common import serialize_document, to_object_id, utc_now


def create_log(
    user_id: str,
    session_id: str,
    action_type: str,
    device_name: Optional[str] = None,
    trigger: Optional[str] = None,
    status: str = "pending",
    details: Optional[dict] = None,
):
    document = {
        "userId": to_object_id(user_id),
        "sessionId": to_object_id(session_id),
        "actionType": action_type,
        "deviceName": device_name,
        "trigger": trigger,
        "status": status,
        "details": details if details is not None else {},
        "timestamp": utc_now(),
    }
    result = get_database()[COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_document(document)


def get_logs_for_session(session_id: str):
    return [
        serialize_document(document)
        for document in get_database()[COLLECTION].find({"sessionId": to_object_id(session_id)})
    ]
