"""MongoDB connection for the MindSpaceAI FastAPI backend."""

import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError


# Load backend/.env regardless of the directory from which the API is started.
BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

MONGODB_URI = os.getenv("MONGODB_URI")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "mindspaceai")

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set in backend/.env")


client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=10000,
)

db = client[MONGODB_DATABASE]


def get_client() -> MongoClient:
    """Return the shared MongoDB client."""
    return client


def get_database():
    """Return the MindSpaceAI MongoDB database."""
    return db



def ensure_indexes() -> None:
    """Create the indexes represented by the original Mongoose schemas."""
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

    db["application_logs"].create_index("userId")
    db["application_logs"].create_index("sessionId")
    db["application_logs"].create_index("timestamp")

def test_connection() -> bool:
    """Ping MongoDB and print a simple connection result."""
    try:
        client.admin.command("ping")
        print("MongoDB connection successful.")
        print(f"Database: {MONGODB_DATABASE}")
        return True
    except PyMongoError as error:
        print("MongoDB connection failed.")
        print(f"Error: {error}")
        return False
