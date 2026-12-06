from app.database import connection


def test_check_connection_reports_connected(monkeypatch):
    class HealthyAdmin:
        @staticmethod
        def command(name):
            assert name == "ping"
            return {"ok": 1}

    class HealthyClient:
        admin = HealthyAdmin()

    monkeypatch.setattr(connection, "get_client", lambda: HealthyClient())

    result = connection.check_connection()

    assert result["connected"] is True
    assert result["database"] == connection.MONGODB_DATABASE
