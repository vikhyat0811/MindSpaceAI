"""MongoDB connection for the MindSpaceAI FastAPI backend."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

MONGODB_URI = os.getenv("MONGODB_URI", "")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "mindspaceai")

_client: Optional[MongoClient] = None
_db = None


def _get_or_create_client() -> MongoClient:
    global _client
    if _client is None:
        if not MONGODB_URI:
            raise RuntimeError("MONGODB_URI is not set in backend/.env")
        _client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=10000)
    return _client


def get_client() -> MongoClient:
    """Return the shared MongoDB client."""
    return _get_or_create_client()


def get_database():
    """Return the MindSpaceAI MongoDB database."""
    global _db
    if _db is None:
        _db = _get_or_create_client()[MONGODB_DATABASE]
    return _db


def ensure_indexes() -> None:
    """Create the indexes required by the MindSpaceAI database layer."""
    db = get_database()
    db["users"].create_index("email", unique=True)

    db["sessions"].create_index("userId")
    db["sessions"].create_index("sessionId", unique=True)

    db["eeg_records"].create_index("userId")
    db["eeg_records"].create_index("sessionId")
    db["eeg_records"].create_index("recordingDate")

    db["analysis_results"].create_index("userId")
    db["analysis_results"].create_index("sessionId")
    db["analysis_results"].create_index("timestamp")

    db["digital_twin"].create_index("userId", unique=True)
    db["digital_twin_rooms"].create_index([("userId", 1), ("roomId", 1)], unique=True)

    db["application_logs"].create_index("userId")
    db["application_logs"].create_index("sessionId")
    db["application_logs"].create_index("timestamp")


def check_connection() -> dict:
    """Return a safe MongoDB connectivity/status response."""
    try:
        get_client().admin.command("ping")
        return {
            "connected": True,
            "database": MONGODB_DATABASE,
            "message": "MongoDB connection successful.",
        }
    except (PyMongoError, RuntimeError) as error:
        return {
            "connected": False,
            "database": MONGODB_DATABASE,
            "message": str(error),
        }


def test_connection() -> bool:
    """Backward-compatible connection test helper."""
    result = check_connection()
    print(result["message"])
    print(f"Database: {MONGODB_DATABASE}")
    return bool(result["connected"])
