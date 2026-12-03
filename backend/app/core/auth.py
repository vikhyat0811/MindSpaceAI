"""Authentication helpers for signed bearer tokens."""

import base64
import hashlib
import hmac
import json
import time

from bson import ObjectId
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import SECRET_KEY
from app.database.connection import get_database
from app.database.repositories._common import serialize_document


_bearer_scheme = HTTPBearer(auto_error=False)
TOKEN_LIFETIME_SECONDS = 60 * 60 * 24


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def _signing_key() -> bytes:
    key = SECRET_KEY
    if len(key.encode("utf-8")) < 32:
        raise HTTPException(
            status_code=503,
            detail="Authentication is unavailable until SECRET_KEY is configured with at least 32 bytes.",
        )
    return key.encode("utf-8")


def ensure_auth_configured() -> None:
    """Fail before mutating account data when token signing is unavailable."""
    _signing_key()


def create_access_token(user_id: str) -> str:
    now = int(time.time())
    header = _b64encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    payload = _b64encode(json.dumps(
        {"sub": user_id, "iat": now, "exp": now + TOKEN_LIFETIME_SECONDS},
        separators=(",", ":"),
    ).encode())
    message = f"{header}.{payload}".encode("ascii")
    signature = _b64encode(hmac.new(_signing_key(), message, hashlib.sha256).digest())
    return f"{header}.{payload}.{signature}"


def _decode_access_token(token: str) -> str:
    try:
        header_part, payload_part, signature_part = token.split(".")
        message = f"{header_part}.{payload_part}".encode("ascii")
        expected = hmac.new(_signing_key(), message, hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _b64decode(signature_part)):
            raise ValueError("Invalid token signature.")
        header = json.loads(_b64decode(header_part))
        payload = json.loads(_b64decode(payload_part))
        if header != {"alg": "HS256", "typ": "JWT"}:
            raise ValueError("Unsupported token header.")
        user_id = payload["sub"]
        if int(payload["exp"]) <= int(time.time()):
            raise ValueError("Token has expired.")
        ObjectId(user_id)
        return user_id
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired bearer token.") from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
):
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer authentication is required.")

    user_id = _decode_access_token(credentials.credentials)
    user = get_database()["users"].find_one({"_id": ObjectId(user_id)})
    if user is None:
        raise HTTPException(status_code=401, detail="Authenticated user no longer exists.")
    user.pop("passwordHash", None)
    return serialize_document(user)
