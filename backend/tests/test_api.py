from fastapi.testclient import TestClient

import app.main as main

from app.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "MindSpaceAI Backend is running"
    }


def test_health_endpoint(monkeypatch):
    class HealthyDatabase:
        @staticmethod
        def command(name):
            assert name == "ping"
            return {"ok": 1}

    monkeypatch.setattr(main, "get_database", lambda: HealthyDatabase())
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }
