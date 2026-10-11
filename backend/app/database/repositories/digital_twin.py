"""Repository for the Digital Twin."""

from typing import Optional

from pymongo import ReturnDocument

from ..connection import get_database
from ..models.digital_twin import COLLECTION
from ._common import serialize_document, to_object_id, utc_now


def upsert_digital_twin(
    user_id: str,
    room_images: Optional[list] = None,
    detected_objects: Optional[list] = None,
    object_states: Optional[dict] = None,
):
    user_object_id = to_object_id(user_id)
    document = {
        "userId": user_object_id,
        "roomImages": room_images if room_images is not None else [],
        "detectedObjects": detected_objects if detected_objects is not None else [],
        "objectStates": object_states if object_states is not None else {},
        "lastUpdated": utc_now(),
    }

    result = get_database()[COLLECTION].find_one_and_update(
        {"userId": user_object_id},
        {"$set": document},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )
    return serialize_document(result)


def get_digital_twin_for_user(user_id: str):
    document = get_database()[COLLECTION].find_one({"userId": to_object_id(user_id)})
    return serialize_document(document) if document else None

def update_device_state_for_user(
    user_id: str,
    device_id: str,
    state: str,
    speed: int | None = None,
) -> bool:
    """Update only an existing device's state in a user's Digital Twin."""

    if (
        not device_id
        or "." in device_id
        or "\x00" in device_id
        or device_id.startswith("$")
    ):
        raise ValueError("Invalid device ID.")

    if state not in {"ON", "OFF"}:
        raise ValueError("Unsupported device state.")

    user_object_id = to_object_id(user_id)
    state_path = f"objectStates.{device_id}"

    fields = {
        f"{state_path}.state": state,
        "lastUpdated": utc_now(),
    }

    if speed is not None:
        fields[f"{state_path}.speed"] = speed

    result = get_database()[COLLECTION].update_one(
        {
            "userId": user_object_id,
            f"{state_path}.state": {"$exists": True},
        },
        {"$set": fields},
    )

    return result.matched_count == 1
