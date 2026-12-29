
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    DateTime,
    CheckConstraint,
    Index,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base


class AuthRateLimit(Base):

    __tablename__ = "auth_rate_limits"

    __table_args__ = (
        CheckConstraint(
            "request_count >= 0",
            name="ck_auth_rate_limit_nonnegative",
        ),
        Index(
            "ix_auth_rate_limits_window_start",
            "window_start",
        ),
    )

    operation: Mapped[str] = mapped_column(
        String(30),
        primary_key=True,
    )

    scope: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
    )

    identity_hash: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
    )

    window_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        primary_key=True,
    )

    request_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
