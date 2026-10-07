from fastapi import FastAPI
from backend.app.database.connection import get_database
from backend.app.routes.users import router as users_router
app = FastAPI(
    title="MindSpaceAI Backend",
    description="Backend API for MindSpaceAI",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "MindSpaceAI Backend is running"
    }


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

app.include_router(users_router)