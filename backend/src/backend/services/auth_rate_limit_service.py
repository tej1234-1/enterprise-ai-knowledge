
import hashlib
import hmac
import logging
import math

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

from sqlalchemy import func, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import APP_ENV, settings
from backend.db.session import SessionLocal
from backend.models.auth_rate_limit import AuthRateLimit


logger = logging.getLogger(__name__)


# Authentication limits
REGISTER_IP_LIMIT = 3
REGISTER_PLATFORM_LIMIT = 20

LOGIN_IP_LIMIT = 10
LOGIN_ACCOUNT_LIMIT = 5
LOGIN_PLATFORM_LIMIT = 100

REGISTER_WINDOW_SECONDS = 86400
LOGIN_WINDOW_SECONDS = 900

CLOUD_MAX_ORGANIZATIONS = 25


def hash_identity(scope: str, identity: str) -> str:

    return hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        f"auth-rate-limit:{scope}:{identity}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def get_window(
    window_seconds: int,
) -> tuple[datetime, int]:

    now = datetime.now(timezone.utc)

    timestamp = int(now.timestamp())

    start_timestamp = (
        timestamp // window_seconds
    ) * window_seconds

    window_start = datetime.fromtimestamp(
        start_timestamp,
        tz=timezone.utc,
    )

    retry_after = max(
        1,
        math.ceil(
            start_timestamp
            + window_seconds
            - now.timestamp()
        ),
    )

    return window_start, retry_after


def reserve_auth_attempt(
    operation: str,
    limits: list[tuple[str, str, int]],
    window_seconds: int,
) -> None:

    if APP_ENV != "cloud":
        return

    if window_seconds < 1 or not limits:
        raise ValueError("Invalid rate limit configuration")

    if any(limit < 1 for _, _, limit in limits):
        raise ValueError("Rate limits must be positive")

    window_start, retry_after = get_window(
        window_seconds
    )

    scope_order = {
        "platform": 0,
        "ip": 1,
        "account": 2,
    }

    ordered_limits = sorted(
        limits,
        key=lambda item: (
            scope_order[item[0]],
            item[1],
        ),
    )

    try:

        with SessionLocal.begin() as db:

            for scope, identity, limit in ordered_limits:

                statement = insert(AuthRateLimit).values(
                    operation=operation,
                    scope=scope,
                    identity_hash=hash_identity(
                        scope,
                        identity,
                    ),
                    window_start=window_start,
                    request_count=1,
                    updated_at=func.now(),
                )

                statement = statement.on_conflict_do_update(
                    index_elements=[
                        AuthRateLimit.operation,
                        AuthRateLimit.scope,
                        AuthRateLimit.identity_hash,
                        AuthRateLimit.window_start,
                    ],
                    set_={
                        "request_count": (
                            AuthRateLimit.request_count + 1
                        ),
                        "updated_at": func.now(),
                    },
                    where=(
                        AuthRateLimit.request_count < limit
                    ),
                ).returning(
                    AuthRateLimit.request_count
                )

                result = db.execute(
                    statement
                ).scalar_one_or_none()

                if result is None:

                    raise HTTPException(
                        status_code=429,
                        detail=(
                            "Too many authentication attempts. "
                            "Please try again later."
                        ),
                        headers={
                            "Retry-After": str(retry_after)
                        },
                    )

    except HTTPException:
        raise

    except SQLAlchemyError:

        logger.error(
            "Authentication rate limit reservation failed"
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Authentication is temporarily unavailable. "
                "Please try again later."
            ),
        ) from None


def reserve_registration_attempt(
    client_ip: str,
) -> None:

    reserve_auth_attempt(
        operation="registration",
        limits=[
            (
                "platform",
                "global",
                REGISTER_PLATFORM_LIMIT,
            ),
            (
                "ip",
                client_ip,
                REGISTER_IP_LIMIT,
            ),
        ],
        window_seconds=REGISTER_WINDOW_SECONDS,
    )


def reserve_login_attempt(
    client_ip: str,
    email: str,
) -> None:

    reserve_auth_attempt(
        operation="login",
        limits=[
            (
                "platform",
                "global",
                LOGIN_PLATFORM_LIMIT,
            ),
            (
                "ip",
                client_ip,
                LOGIN_IP_LIMIT,
            ),
            (
                "account",
                email.strip().lower(),
                LOGIN_ACCOUNT_LIMIT,
            ),
        ],
        window_seconds=LOGIN_WINDOW_SECONDS,
    )


def cleanup_expired_auth_limits() -> int:

    if APP_ENV != "cloud":
        return 0

    cutoff = (
        datetime.now(timezone.utc)
        - timedelta(days=2)
    )

    with SessionLocal.begin() as db:

        result = db.execute(
            delete(AuthRateLimit).where(
                AuthRateLimit.window_start < cutoff
            )
        )

        return result.rowcount
