
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.main import app
from backend.core.dependencies import get_current_user


@pytest.fixture
def client():
    original_overrides = app.dependency_overrides.copy()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)


def mock_user(role="member", organization_id=1):
    return SimpleNamespace(
        id=999999,
        organization_id=organization_id,
        name="Automated Test User",
        email="automated-test@example.com",
        role=role,
        is_active=True,
    )


def authenticate_as(role, organization_id=1):
    app.dependency_overrides[get_current_user] = (
        lambda: mock_user(role, organization_id)
    )


def test_admin_can_access_admin_endpoint(client):
    authenticate_as("admin")

    response = client.get("/api/v1/auth/admin")

    assert response.status_code == 200


def test_member_cannot_access_admin_endpoint(client):
    authenticate_as("member")

    response = client.get("/api/v1/auth/admin")

    assert response.status_code == 403


def test_member_can_access_own_profile(client):
    authenticate_as("member")

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["role"] == "member"


def test_admin_can_access_own_profile(client):
    authenticate_as("admin")

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_member_cannot_upload_document(client):
    authenticate_as("member")

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "test.pdf",
                b"%PDF-1.4 test",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 403


def test_member_cannot_delete_document(client):
    authenticate_as("member")

    response = client.delete(
        "/api/v1/documents/999999"
    )

    assert response.status_code == 403


def test_member_cannot_process_document(client):
    authenticate_as("member")

    response = client.post(
        "/api/v1/documents/999999/process"
    )

    assert response.status_code == 403


def test_member_cannot_generate_chunks(client):
    authenticate_as("member")

    response = client.post(
        "/api/v1/documents/999999/chunk"
    )

    assert response.status_code == 403


def test_member_cannot_generate_embeddings(client):
    authenticate_as("member")

    response = client.post(
        "/api/v1/documents/999999/embed"
    )

    assert response.status_code == 403


def test_first_organization_identity(client):
    authenticate_as("member", organization_id=1)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["organization_id"] == 1


def test_second_organization_identity(client):
    authenticate_as("member", organization_id=2)

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    assert response.json()["organization_id"] == 2


def test_unauthenticated_search_is_rejected(client):
    response = client.post(
        "/api/v1/search",
        json={"query": "company policy"},
    )

    assert response.status_code == 401


def test_unauthenticated_rag_is_rejected(client):
    response = client.post(
        "/api/v1/rag/ask",
        json={"question": "What is the company policy?"},
    )

    assert response.status_code == 401


def test_unauthenticated_document_access_is_rejected(client):
    response = client.get(
        "/api/v1/documents/999999"
    )

    assert response.status_code == 401


def test_unauthenticated_conversation_access_is_rejected(client):
    response = client.get(
        "/api/v1/conversations/999999"
    )

    assert response.status_code == 401
