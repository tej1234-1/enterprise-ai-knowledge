
import logging

from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import APP_ENV
from backend.db.session import SessionLocal
from backend.models.api_usage import APIUsage


logger = logging.getLogger(__name__)


# Daily application limits
AI_USER_DAILY_LIMIT = 10
AI_ORGANIZATION_DAILY_LIMIT = 20
AI_PLATFORM_DAILY_LIMIT = 50

SEARCH_USER_DAILY_LIMIT = 20
SEARCH_ORGANIZATION_DAILY_LIMIT = 40
SEARCH_PLATFORM_DAILY_LIMIT = 100

PLATFORM_SCOPE_ID = 0


def get_retry_after() -> int:
    now = datetime.now(timezone.utc)

    tomorrow = (now + timedelta(days=1)).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )

    return max(
        1,
        int((tomorrow - now).total_seconds()) + 1,
    )


def reserve_quota(
    operation: str,
    limits: list[tuple[str, int, int]],
    units: int = 1,
) -> None:

    # Local development remains unrestricted.
    if APP_ENV != "cloud":
        return

    if units < 1:
        raise ValueError("Quota units must be positive")

    if not limits:
        raise ValueError("Quota limits cannot be empty")

    usage_date = datetime.now(timezone.utc).date()

    # Consistent locking order prevents avoidable deadlocks.
    scope_order = {
        "platform": 0,
        "organization": 1,
        "user": 2,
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

            for scope, scope_id, limit in ordered_limits:

                if units > limit:
                    raise HTTPException(
                        status_code=429,
                        detail="Daily usage limit reached.",
                        headers={
                            "Retry-After": str(get_retry_after())
                        },
                    )

                statement = insert(APIUsage).values(
                    usage_date=usage_date,
                    scope=scope,
                    scope_id=scope_id,
                    operation=operation,
                    request_count=units,
                    updated_at=func.now(),
                )

                statement = statement.on_conflict_do_update(
                    index_elements=[
                        APIUsage.usage_date,
                        APIUsage.scope,
                        APIUsage.scope_id,
                        APIUsage.operation,
                    ],
                    set_={
                        "request_count": (
                            APIUsage.request_count + units
                        ),
                        "updated_at": func.now(),
                    },
                    where=(
                        APIUsage.request_count + units <= limit
                    ),
                ).returning(APIUsage.request_count)

                result = db.execute(
                    statement
                ).scalar_one_or_none()

                if result is None:
                    raise HTTPException(
                        status_code=429,
                        detail=(
                            "Daily usage limit reached. "
                            "Please try again after the reset."
                        ),
                        headers={
                            "Retry-After": str(get_retry_after())
                        },
                    )

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.error(
            "Quota reservation failed for operation: %s",
            operation,
        )

        raise HTTPException(
            status_code=503,
            detail=(
                "Usage verification is temporarily "
                "unavailable. Please try again later."
            ),
        ) from None


def reserve_ai_quota(
    user_id: int,
    organization_id: int,
) -> None:

    reserve_quota(
        operation="ai_generation",
        limits=[
            (
                "platform",
                PLATFORM_SCOPE_ID,
                AI_PLATFORM_DAILY_LIMIT,
            ),
            (
                "organization",
                organization_id,
                AI_ORGANIZATION_DAILY_LIMIT,
            ),
            (
                "user",
                user_id,
                AI_USER_DAILY_LIMIT,
            ),
        ],
    )


def reserve_search_quota(
    user_id: int,
    organization_id: int,
) -> None:

    reserve_quota(
        operation="semantic_search",
        limits=[
            (
                "platform",
                PLATFORM_SCOPE_ID,
                SEARCH_PLATFORM_DAILY_LIMIT,
            ),
            (
                "organization",
                organization_id,
                SEARCH_ORGANIZATION_DAILY_LIMIT,
            ),
            (
                "user",
                user_id,
                SEARCH_USER_DAILY_LIMIT,
            ),
        ],
    )

# Daily embedding limits
EMBEDDING_USER_DAILY_LIMIT = 100
EMBEDDING_ORGANIZATION_DAILY_LIMIT = 200
EMBEDDING_PLATFORM_DAILY_LIMIT = 500

CLOUD_MAX_CHUNKS_PER_DOCUMENT = 50
CLOUD_MAX_DOCUMENTS_PER_ORGANIZATION = 5
CLOUD_MAX_UPLOAD_SIZE_MB = 5


def reserve_embedding_quota(
    user_id: int,
    organization_id: int,
    units: int = 1,
) -> None:

    reserve_quota(
        operation="embedding",
        limits=[
            (
                "platform",
                PLATFORM_SCOPE_ID,
                EMBEDDING_PLATFORM_DAILY_LIMIT,
            ),
            (
                "organization",
                organization_id,
                EMBEDDING_ORGANIZATION_DAILY_LIMIT,
            ),
            (
                "user",
                user_id,
                EMBEDDING_USER_DAILY_LIMIT,
            ),
        ],
        units=units,
    )
