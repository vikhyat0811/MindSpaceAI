"""Repository for the sessions collection."""

from ..connection import get_database
from ..models.session import COLLECTION
from ._common import serialize_document, to_object_id, utc_now


def create_session(user_id: str, session_id: str):
    db = get_database()
    if not db["users"].find_one({"_id": to_object_id(user_id)}):
        raise ValueError("User does not exist")

    now = utc_now()
    document = {
        "userId": to_object_id(user_id),
        "sessionId": session_id,
        "startTime": now,
        "endTime": None,
        "status": "active",
        "createdAt": now,
        "updatedAt": now,
    }
    result = db[COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_document(document)


def get_sessions_for_user(user_id: str):
    return [
        serialize_document(document)
        for document in get_database()[COLLECTION].find({"userId": to_object_id(user_id)})
    ]


def get_session(session_id: str):
    """Get a session by its MongoDB document id."""
    document = get_database()[COLLECTION].find_one({"_id": to_object_id(session_id)})
    return serialize_document(document) if document else None


def get_session_by_public_id(session_id: str):
    """Get a session by the application's unique sessionId string."""
    document = get_database()[COLLECTION].find_one({"sessionId": session_id})
    return serialize_document(document) if document else None


def get_session_for_user(session_id: str, user_id: str, active_only: bool = False):
    """Return a session only when it belongs to the given user."""
    query = {
        "_id": to_object_id(session_id),
        "userId": to_object_id(user_id),
    }
    if active_only:
        query["status"] = "active"
    document = get_database()[COLLECTION].find_one(query)
    return serialize_document(document) if document else None
