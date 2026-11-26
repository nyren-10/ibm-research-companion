"""Integration tests for FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    """Verify health endpoint reports status, granite model, and mode."""
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "granite_model" in data
    assert data["granite_model"] == "watsonx/ibm/granite-4-h-small"
    assert "mode" in data


def test_demo_topics_endpoint():
    """Verify demo topics list contains conflicting topics."""
    response = client.get("/api/demo-topics")
    assert response.status_code == 200
    topics = response.json()
    assert len(topics) >= 4
    assert any("DPO" in t["title"] or "Direct Preference Optimization" in t["title"] for t in topics)


def test_research_execution_and_session_flow():
    """Verify starting research and reading session payload."""
    resp = client.post("/api/research", json={"query": "test direct preference optimization", "session_id": "test_api_sess"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["session_id"] == "test_api_sess"
    assert "stream_url" in data
