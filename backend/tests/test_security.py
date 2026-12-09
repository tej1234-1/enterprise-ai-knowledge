
from datetime import datetime, timedelta, timezone

import jwt

from backend.core.config import settings
from backend.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_is_hashed():
    password = "ExampleTestPassword123!"
    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2")


def test_correct_password_verification():
    password = "ExampleTestPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_incorrect_password_verification():
    hashed = hash_password("ExampleTestPassword123!")

    assert verify_password("WrongPassword456!", hashed) is False


def test_password_hashes_are_unique():
    password = "ExampleTestPassword123!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


def test_access_token_creation():
    token = create_access_token(123)

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


def test_access_token_decoding():
    token = create_access_token(123)
    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == "123"


def test_access_token_contains_expiration():
    token = create_access_token(123)
    payload = decode_access_token(token)

    assert payload is not None
    assert "exp" in payload
    assert payload["exp"] > datetime.now(timezone.utc).timestamp()


def test_invalid_token_is_rejected():
    assert decode_access_token("invalid-token") is None


def test_expired_token_is_rejected():
    payload = {
        "sub": "123",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    assert decode_access_token(token) is None


def test_wrong_signature_is_rejected():
    payload = {
        "sub": "123",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
    }

    token = jwt.encode(
        payload,
        "untrusted-test-signing-key-not-the-real-secret",
        algorithm=settings.ALGORITHM,
    )

    assert decode_access_token(token) is None


def test_different_users_have_different_subjects():
    first_token = create_access_token(123)
    second_token = create_access_token(456)

    first_payload = decode_access_token(first_token)
    second_payload = decode_access_token(second_token)

    assert first_payload is not None
    assert second_payload is not None
    assert first_payload["sub"] != second_payload["sub"]
