from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.app.database.repositories.users import (
    create_user,
    get_all_users,
    get_user_by_id,
)


router = APIRouter(prefix="/api/users", tags=["Users"])


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    preferences: Optional[dict] = None


@router.post("/", status_code=201)
def create_user_route(user: UserCreate):
    try:
        created_user = create_user(
            name=user.name,
            email=user.email,
            password=user.password,
            preferences=user.preferences,
        )

        return {
            "success": True,
            "user": created_user,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@router.get("/")
def get_users_route():
    try:
        users = get_all_users()

        return {
            "success": True,
            "users": users,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@router.get("/{user_id}")
def get_user_route(user_id: str):
    try:
        user = get_user_by_id(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        return {
            "success": True,
            "user": user,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )