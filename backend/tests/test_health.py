
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_application_info():
    response = client.get("/api/v1/info")

    assert response.status_code == 200
    assert isinstance(response.json(), dict)


def test_openapi_schema():
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "paths" in response.json()


def test_unknown_endpoint():
    response = client.get("/nonexistent-test-route")

    assert response.status_code == 404


def test_protected_auth_endpoint():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_protected_documents_endpoint():
    response = client.get("/api/v1/documents")

    assert response.status_code == 401


def test_protected_conversations_endpoint():
    response = client.get("/api/v1/conversations")

    assert response.status_code == 401
