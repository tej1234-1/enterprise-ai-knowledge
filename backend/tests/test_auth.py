
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)

AUTH_URL = "/api/v1/auth"


def test_login_requires_email():
    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "password": "ExamplePassword123!"
        },
    )

    assert response.status_code == 422


def test_login_requires_password():
    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": "test@example.com"
        },
    )

    assert response.status_code == 422


def test_login_rejects_invalid_email():
    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": "invalid-email",
            "password": "ExamplePassword123!",
        },
    )

    assert response.status_code == 422


def test_login_rejects_empty_request():
    response = client.post(
        f"{AUTH_URL}/login",
        json={},
    )

    assert response.status_code == 422


def test_registration_requires_fields():
    response = client.post(
        f"{AUTH_URL}/register",
        json={},
    )

    assert response.status_code == 422


def test_registration_rejects_invalid_email():
    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "organization_name": "Test Organization",
            "organization_slug": "test-organization",
            "name": "Test User",
            "email": "invalid-email",
            "password": "ExamplePassword123!",
        },
    )

    assert response.status_code == 422


def test_registration_rejects_short_password():
    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "organization_name": "Test Organization",
            "organization_slug": "test-organization",
            "name": "Test User",
            "email": "test@example.com",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_me_requires_authentication():
    response = client.get(f"{AUTH_URL}/me")

    assert response.status_code == 401


def test_me_rejects_invalid_token():
    response = client.get(
        f"{AUTH_URL}/me",
        headers={
            "Authorization": "Bearer invalid-test-token"
        },
    )

    assert response.status_code == 401


def test_admin_requires_authentication():
    response = client.get(f"{AUTH_URL}/admin")

    assert response.status_code == 401


def test_admin_rejects_invalid_token():
    response = client.get(
        f"{AUTH_URL}/admin",
        headers={
            "Authorization": "Bearer invalid-test-token"
        },
    )

    assert response.status_code == 401


def test_me_rejects_invalid_authentication_scheme():
    response = client.get(
        f"{AUTH_URL}/me",
        headers={
            "Authorization": "Basic invalid-credentials"
        },
    )

    assert response.status_code == 401
