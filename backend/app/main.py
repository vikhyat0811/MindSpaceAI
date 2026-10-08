from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import get_database, ensure_indexes
from app.api.router import api_router
from app.routes.users import router as users_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Initialize MongoDB indexes when the backend starts.
    try:
        ensure_indexes()
        print("MongoDB indexes ready.")
    except Exception as exc:
        print(f"MongoDB initialization warning: {exc}")
    yield


app = FastAPI(
    title="MindSpaceAI Backend",
    description="Backend API for MindSpaceAI",
    version="1.0.0",
    lifespan=lifespan
)


# Centralized API routes
app.include_router(api_router)

# Existing user routes
app.include_router(users_router)


@app.get("/")
def root():
    return {"message": "MindSpaceAI Backend is running"}


@app.get("/health")
def health_check():
    try:
        db = get_database()
        db.command("ping")

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as error:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(error)
        }