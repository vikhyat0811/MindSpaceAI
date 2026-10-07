import os
from pathlib import Path

from dotenv import load_dotenv

# backend/app/core/config.py
# Loads environment configuration without hard-coding secrets.

APP_DIR = Path(__file__).resolve().parents[1]
BACKEND_DIR = APP_DIR.parent

ENV_FILE = BACKEND_DIR / ".env"
load_dotenv(ENV_FILE)

APP_NAME = os.getenv("APP_NAME", "MindSpaceAI Backend")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")

HOST = os.getenv("HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# CORS origins are configured through the environment.
# Example:
# CORS_ORIGINS=http://localhost:8080,http://10.0.2.2:8000
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

# Database configuration is intentionally read from the environment.
# MongoDB implementation remains part of Part 05.
MONGODB_URI = os.getenv("MONGODB_URI", "")
MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "mindspaceai")

# Authentication/security configuration.
# JWT implementation is intentionally not added here because the final
# authentication mechanism has not yet been frozen.
SECRET_KEY = os.getenv("SECRET_KEY", "")


def get_config() -> dict:
    """Return the current application configuration as a dictionary."""
    return {
        "app_name": APP_NAME,
        "app_version": APP_VERSION,
        "environment": ENVIRONMENT,
        "host": HOST,
        "port": PORT,
        "cors_origins": CORS_ORIGINS,
        "mongodb_database": MONGODB_DATABASE,
    }
