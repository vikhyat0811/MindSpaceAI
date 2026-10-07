"""MindSpaceAI MongoDB database layer."""

from .connection import get_database, get_client, test_connection, ensure_indexes

__all__ = ["get_database", "get_client", "test_connection", "ensure_indexes"]
