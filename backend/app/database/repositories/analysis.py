"""Repository for analysis results."""

from typing import Optional

from ..connection import get_database
from ..models.analysis_result import COLLECTION
from ._common import serialize_document, to_object_id, utc_now


def create_analysis_result(
    user_id: str,
    session_id: str,
    eeg_record_id: str,
    predicted_intention: str,
    confidence: float,
    extracted_features: Optional[dict] = None,
):
    now = utc_now()
    document = {
        "userId": to_object_id(user_id),
        "sessionId": to_object_id(session_id),
        "eegRecordId": to_object_id(eeg_record_id),
        "predictedIntention": predicted_intention,
        "confidence": confidence,
        "extractedFeatures": extracted_features if extracted_features is not None else {},
        "timestamp": now,
    }
    result = get_database()[COLLECTION].insert_one(document)
    document["_id"] = result.inserted_id
    return serialize_document(document)


def get_analysis_for_session(session_id: str):
    return [
        serialize_document(document)
        for document in get_database()[COLLECTION].find({"sessionId": to_object_id(session_id)})
    ]
