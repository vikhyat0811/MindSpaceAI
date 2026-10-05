from fastapi import FastAPI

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
    return {
        "status": "healthy"
    }