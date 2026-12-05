"""Room-scoped Digital Twin persistence and virtual-room lifecycle."""

from uuid import uuid4

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..connection import get_database
from ..models.digital_twin import COLLECTION
from ._common import serialize_document, to_object_id, utc_now
from ...digital_twin.environment import create_default_environment

DEFAULT_ROOM_ID = "room_default"


def _device_states(environment):
    return {
        device.device_id: {
            "name": device.name, "deviceType": device.device_type, "state": device.state,
            "speed": device.speed,
            "position": list(device.position) if device.position is not None else None,
            "availableActions": list(device.available_actions),
        }
        for device in environment.devices.values()
    }


def _new_room_document(user_object_id, room_id, name, devices=None, environment_id=None):
    return {
        "userId": user_object_id, "roomId": room_id,
        "environmentId": environment_id or f"env-{uuid4().hex[:12]}",
        "environmentName": name, "roomImages": [], "detectedObjects": [],
        "objectStates": devices or {}, "version": 1, "createdAt": utc_now(),
        "lastUpdated": utc_now(), "intentWorkflow": {}, "intentActionMappings": {},
    }


def list_rooms_for_user(user_id: str) -> list[dict]:
    get_or_create_digital_twin_for_user(user_id)
    docs = get_database()[COLLECTION].find({"userId": to_object_id(user_id)}).sort("createdAt", 1)
    return [serialize_document(doc) for doc in docs]


def create_room_for_user(user_id: str, name: str) -> dict:
    clean_name = " ".join(name.split()).strip()
    if not clean_name or len(clean_name) > 80:
        raise ValueError("Room name must contain 1 to 80 characters.")
    user_object_id = to_object_id(user_id)
    doc = _new_room_document(user_object_id, f"room_{uuid4().hex}", clean_name)
    result = get_database()[COLLECTION].insert_one(doc)
    doc["_id"] = result.inserted_id
    return serialize_document(doc)


def rename_room_for_user(user_id: str, room_id: str, name: str) -> dict | None:
    clean_name = " ".join(name.split()).strip()
    if not clean_name or len(clean_name) > 80:
        raise ValueError("Room name must contain 1 to 80 characters.")
    user_object_id = to_object_id(user_id)
    result = get_database()[COLLECTION].find_one_and_update(
        {"userId": user_object_id, "roomId": room_id},
        {"$set": {"environmentName": clean_name, "lastUpdated": utc_now()}, "$inc": {"version": 1}},
        return_document=ReturnDocument.AFTER,
    )
    return serialize_document(result) if result else None


def delete_room_for_user(user_id: str, room_id: str) -> bool:
    user_object_id = to_object_id(user_id)
    if room_id == DEFAULT_ROOM_ID:
        raise ValueError("The original Virtual Room is kept to preserve existing account data.")
    collection = get_database()[COLLECTION]
    owned = collection.find_one({"userId": user_object_id, "roomId": room_id}, {"_id": 1})
    if owned is None:
        return False
    if collection.count_documents({"userId": user_object_id}) <= 1:
        raise ValueError("Keep at least one Virtual Room in your account.")
    return collection.delete_one({"_id": owned["_id"], "userId": user_object_id}).deleted_count == 1


def get_digital_twin_for_user(user_id: str, room_id: str | None = None):
    doc = get_database()[COLLECTION].find_one({
        "userId": to_object_id(user_id), "roomId": room_id or DEFAULT_ROOM_ID,
    })
    return serialize_document(doc) if doc else None


def get_or_create_digital_twin_for_user(user_id: str, room_id: str | None = None):
    """Ensure a room exists, lazily copying legacy single-room state without deleting it."""
    user_object_id = to_object_id(user_id)
    room_id = room_id or DEFAULT_ROOM_ID
    collection = get_database()[COLLECTION]
    existing = collection.find_one({"userId": user_object_id, "roomId": room_id})
    if existing:
        return serialize_document(existing)
    if room_id != DEFAULT_ROOM_ID:
        raise ValueError("Virtual Room not found.")

    database = get_database()
    legacy = database["digital_twin"].find_one({"userId": user_object_id})
    if legacy:
        user = database["users"].find_one({"_id": user_object_id}) or {}
        prefs = (user.get("preferences") or {}).get("agentic_ai") or {}
        doc = {
            **legacy,
            "_id": None,
            "roomId": DEFAULT_ROOM_ID,
            "environmentName": legacy.get("environmentName") or "My Virtual Room",
            "intentWorkflow": prefs.get("intent_workflow") or {},
            "intentActionMappings": prefs.get("intent_to_action") or {},
            "createdAt": legacy.get("createdAt") or utc_now(),
        }
        doc.pop("_id", None)
    else:
        environment = create_default_environment()
        doc = _new_room_document(
            user_object_id, DEFAULT_ROOM_ID,
            environment.name or "My Virtual Room", _device_states(environment), environment.environment_id,
        )
        doc["detectedObjects"] = environment.detected_objects
        user = database["users"].find_one({"_id": user_object_id}) or {}
        prefs = (user.get("preferences") or {}).get("agentic_ai") or {}
        doc["intentWorkflow"] = prefs.get("intent_workflow") or {}
        doc["intentActionMappings"] = prefs.get("intent_to_action") or {}
    doc.update({"userId": user_object_id, "roomId": DEFAULT_ROOM_ID})
    doc.pop("_id", None)
    try:
        inserted = collection.find_one_and_update(
            {"userId": user_object_id, "roomId": DEFAULT_ROOM_ID},
            {"$setOnInsert": doc}, upsert=True, return_document=ReturnDocument.AFTER,
        )
    except DuplicateKeyError:
        inserted = collection.find_one({"userId": user_object_id, "roomId": DEFAULT_ROOM_ID})
    if inserted is None:
        raise RuntimeError("Digital Twin could not be initialized.")
    return serialize_document(inserted)


def upsert_digital_twin(user_id, room_images=None, detected_objects=None, object_states=None, room_id=None):
    user_object_id = to_object_id(user_id)
    current = get_or_create_digital_twin_for_user(user_id, room_id)
    fields = {"lastUpdated": utc_now()}
    if room_images is not None: fields["roomImages"] = room_images
    if detected_objects is not None: fields["detectedObjects"] = detected_objects
    if object_states is not None: fields["objectStates"] = object_states
    result = get_database()[COLLECTION].find_one_and_update(
        {"userId": user_object_id, "roomId": current["roomId"]},
        {"$set": fields, "$inc": {"version": 1}}, return_document=ReturnDocument.AFTER,
    )
    return serialize_document(result)


def save_room_intent_workflow(user_id: str, room_id: str, mapping: dict) -> None:
    result = get_database()[COLLECTION].update_one(
        {"userId": to_object_id(user_id), "roomId": room_id},
        {"$set": {"intentWorkflow": mapping, "lastUpdated": utc_now()},
         "$unset": {"pendingSequenceAction": ""}, "$inc": {"version": 1}},
    )
    if result.matched_count != 1: raise ValueError("Virtual Room not found.")


def save_room_intent_action_mappings(user_id: str, room_id: str, mappings: dict) -> None:
    result = get_database()[COLLECTION].update_one(
        {"userId": to_object_id(user_id), "roomId": room_id},
        {"$set": {"intentActionMappings": mappings, "lastUpdated": utc_now()}, "$inc": {"version": 1}},
    )
    if result.matched_count != 1: raise ValueError("Virtual Room not found.")


def add_device_for_user(user_id, device_id, device, room_id=None) -> bool:
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    result = get_database()[COLLECTION].update_one(
        {"userId": to_object_id(user_id), "roomId": room["roomId"], f"objectStates.{device_id}": {"$exists": False}},
        {"$set": {f"objectStates.{device_id}": device, "lastUpdated": utc_now()}, "$inc": {"version": 1}},
    )
    return result.matched_count == 1


def add_devices_for_user(user_id: str, devices: dict[str, dict], room_id: str) -> bool:
    """Atomically append a reviewed set of devices to one room Twin."""
    if not devices:
        return False
    for device_id in devices:
        if not device_id or "." in device_id or "\x00" in device_id or device_id.startswith("$"):
            raise ValueError("Invalid device ID.")
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    fields = {f"objectStates.{device_id}": device for device_id, device in devices.items()}
    query = {"userId": to_object_id(user_id), "roomId": room["roomId"]}
    query["version"] = room["version"] if "version" in room else {"$exists": False}
    query.update({f"objectStates.{device_id}": {"$exists": False} for device_id in devices})
    result = get_database()[COLLECTION].update_one(
        query,
        {"$set": {**fields, "lastUpdated": utc_now()}, "$inc": {"version": 1}},
    )
    return result.matched_count == 1


def remove_device_for_user(user_id, device_id, room_id=None) -> bool:
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    query = {"userId": to_object_id(user_id), "roomId": room["roomId"], f"objectStates.{device_id}": {"$exists": True}}
    result = get_database()[COLLECTION].update_one(query, {
        "$unset": {f"objectStates.{device_id}": ""}, "$set": {"lastUpdated": utc_now()}, "$inc": {"version": 1},
    })
    return result.matched_count == 1


def set_selected_device_for_user(user_id, device_id, room_id=None, expected_version=None) -> bool:
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    query = {"userId": to_object_id(user_id), "roomId": room["roomId"]}
    version = expected_version if expected_version is not None else room.get("version")
    query["version"] = version if version is not None else {"$exists": False}
    query["pendingSequenceAction.status"] = {"$ne": "EXECUTING"}
    result = get_database()[COLLECTION].update_one(
        query,
        {"$set": {"selectedDeviceId": device_id, "lastUpdated": utc_now()},
         "$unset": {"pendingSequenceAction": ""}, "$inc": {"version": 1}},
    )
    return result.matched_count == 1


def clear_selected_device_for_user(user_id, room_id=None, expected_version=None) -> bool:
    """Clear the active room selection and any unconfirmed room action."""
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    query = {"userId": to_object_id(user_id), "roomId": room["roomId"]}
    version = expected_version if expected_version is not None else room.get("version")
    query["version"] = version if version is not None else {"$exists": False}
    query["pendingSequenceAction.status"] = {"$ne": "EXECUTING"}
    result = get_database()[COLLECTION].update_one(
        query,
        {
            "$unset": {"selectedDeviceId": "", "pendingSequenceAction": ""},
            "$set": {"lastUpdated": utc_now()},
            "$inc": {"version": 1},
        },
    )
    return result.matched_count == 1


def save_pending_sequence_action(user_id, action, room_id=None, expected_version=None) -> bool:
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    query = {
        "userId": to_object_id(user_id),
        "roomId": room["roomId"],
        "pendingSequenceAction": {"$exists": False},
    }
    version = expected_version if expected_version is not None else room.get("version")
    query["version"] = version if version is not None else {"$exists": False}
    result = get_database()[COLLECTION].update_one(
        query,
        {"$set": {"pendingSequenceAction": action, "lastUpdated": utc_now()}, "$inc": {"version": 1}},
    )
    return result.matched_count == 1


def clear_pending_sequence_action(user_id, action_id, room_id=None) -> bool:
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    result = get_database()[COLLECTION].update_one({"userId": to_object_id(user_id), "roomId": room["roomId"], "pendingSequenceAction.action_id": action_id},
        {"$unset": {"pendingSequenceAction": ""}, "$set": {"lastUpdated": utc_now()}, "$inc": {"version": 1}})
    return result.matched_count == 1


def claim_pending_sequence_action(user_id, action_id, room_id=None):
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    doc = get_database()[COLLECTION].find_one_and_update({"userId": to_object_id(user_id), "roomId": room["roomId"],
        "pendingSequenceAction.action_id": action_id, "pendingSequenceAction.status": "PENDING"},
        {"$set": {"pendingSequenceAction.status": "EXECUTING", "lastUpdated": utc_now()}}, return_document=ReturnDocument.AFTER)
    return serialize_document(doc) if doc else None


def update_device_state_for_user(user_id, device_id, state, expected_state, speed=None, properties=None,
                                 last_execution=None, expected_version=None, room_id=None) -> bool:
    if not device_id or "." in device_id or "\x00" in device_id or device_id.startswith("$"):
        raise ValueError("Invalid device ID.")
    if state not in {"ON", "OFF"} or expected_state not in {"ON", "OFF"}:
        raise ValueError("Unsupported device state.")
    room = get_or_create_digital_twin_for_user(user_id, room_id)
    path = f"objectStates.{device_id}"
    fields = {f"{path}.state": state, "lastUpdated": utc_now()}
    if speed is not None: fields[f"{path}.speed"] = speed
    if properties is not None:
        fields[f"{path}.properties"] = properties
        if "speed" in properties:
            fields[f"{path}.speed"] = properties["speed"]
    if last_execution is not None: fields["lastExecution"] = last_execution
    query = {"userId": to_object_id(user_id), "roomId": room["roomId"], f"{path}.state": expected_state}
    if expected_version is not None: query["version"] = expected_version
    return get_database()[COLLECTION].update_one(query, {"$set": fields, "$inc": {"version": 1}}).matched_count == 1
