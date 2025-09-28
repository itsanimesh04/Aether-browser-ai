"""Basic unit tests for the API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data
    assert "timestamp" in data


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Web Navigator AI Agent"
    assert data["status"] == "running"


def test_create_task():
    """Test task creation endpoint."""
    response = client.post(
        "/api/v1/task",
        json={"instruction": "Search for Python tutorials"}  # use json, not data
    )
    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["status"] == "completed"


def test_task_result():
    """Test getting task result."""
    # First create a task
    create_response = client.post(
        "/api/v1/task",
        json={"instruction": "Test instruction"}  # use json, not data
    )
    assert create_response.status_code == 200
    task_data = create_response.json()
    assert "task_id" in task_data
    task_id = task_data["task_id"]

    # Then get the result
    response = client.get(f"/api/v1/result/{task_id}")
    assert response.status_code == 200
    data = response.json()
    assert "result" in data
    assert data["task_id"] == task_id
