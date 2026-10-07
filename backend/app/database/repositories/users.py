"""Repository for the users collection."""

from typing import Optional

import bcrypt

from ..connection import get_database
from ..models.user import COLLECTION
from ._common import serialize_document


def create_user(name: str, email: str, password: str, preferences: Optional[dict] = None):
    db = get_database()
    collection = db[COLLECTION]
    email = email.strip().lower()

    if collection.find_one({"email": email}):
        raise ValueError("Email already exists")

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    document = {
        "name": name.strip(),
        "email": email,
        "passwordHash": password_hash,
        "preferences": preferences if preferences is not None else {},
    }

    result = collection.insert_one(document)
    document["_id"] = result.inserted_id
    document.pop("passwordHash", None)
    return serialize_document(document)


def get_all_users():
    return [
        serialize_document({key: value for key, value in user.items() if key != "passwordHash"})
        for user in get_database()[COLLECTION].find()
    ]


def get_user_by_id(user_id: str):
    from ._common import to_object_id

    user = get_database()[COLLECTION].find_one({"_id": to_object_id(user_id)})
    if not user:
        return None
    user.pop("passwordHash", None)
    return serialize_document(user)
