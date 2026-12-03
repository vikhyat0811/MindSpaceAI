"""Repository for EEG records."""

from typing import Optional

from ..connection import get_database
from ..models.eeg_record import COLLECTION
from ._common import serialize_document, to_object_id, utc_now


def create_eeg_record(
    user_id: str,
    session_id: str,
    file_name: str,
    prediction: Optional[str] = None,
    confidence: Optional[float] = None,
):
    db = get_database()

    if not db["users"].find_one({"_id": to_object_id(user_id)}):
        raise ValueError("User not found")
    if not db["sessions"].find_one({
        "_id": to_object_id(session_id),
        "userId": to_object_id(user_id),
        "status": "active",
    }):
        raise ValueError("Active session not found for this user")

    now = utc_now()
    document = {
        "userId": to_object_id(user_id),
        "sessionId": to_object_id(session_id),
        "fileName": file_name,
        "recordingDate": now,
        "status": "processed" if prediction is not None else "uploaded",
        "prediction": prediction,
        "confidence": confidence,
        "createdAt": now,
        "updatedAt": now,
    }
    result = db[COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_document(document)


def get_eeg_records_for_user(user_id: str):
    return [
        serialize_document(document)
        for document in get_database()[COLLECTION].find({"userId": to_object_id(user_id)})
    ]
