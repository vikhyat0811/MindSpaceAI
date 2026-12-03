"""Registration and login endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from app.core.auth import create_access_token, ensure_auth_configured
from app.core.security import verify_password
from app.database.connection import get_database
from app.database.models.user import COLLECTION
from app.database.repositories.digital_twin import get_or_create_digital_twin_for_user
from app.database.repositories.users import create_user


router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegistrationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1, max_length=120)
    email: str = Field(..., min_length=3, max_length=254)
    password: str = Field(..., min_length=8, max_length=128)
    preferences: dict = Field(default_factory=dict)


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(..., min_length=3, max_length=254)
    password: str = Field(..., min_length=1, max_length=128)


@router.post("/register", status_code=201)
def register(request: RegistrationRequest):
    try:
        ensure_auth_configured()
        user = create_user(
            name=request.name,
            email=request.email,
            password=request.password,
            preferences=request.preferences,
        )
        get_or_create_digital_twin_for_user(user["_id"])
        token = create_access_token(user["_id"])
        return {"access_token": token, "token_type": "bearer", "user": user}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login")
def login(request: LoginRequest):
    ensure_auth_configured()
    user = get_database()[COLLECTION].find_one({"email": request.email.strip().lower()})
    if user is None or not verify_password(request.password, user.get("passwordHash", "")):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")

    get_or_create_digital_twin_for_user(str(user["_id"]))
    public_user = {key: value for key, value in user.items() if key != "passwordHash"}
    from app.database.repositories._common import serialize_document

    return {
        "access_token": create_access_token(str(user["_id"])),
        "token_type": "bearer",
        "user": serialize_document(public_user),
    }
