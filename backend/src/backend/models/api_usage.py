
from datetime import date, datetime

from sqlalchemy import (
    String,
    Integer,
    Date,
    DateTime,
    CheckConstraint,
    func,
)

from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base


class APIUsage(Base):

    __tablename__ = "api_usage"

    __table_args__ = (
        CheckConstraint(
            "request_count >= 0",
            name="ck_api_usage_nonnegative",
        ),
    )

    usage_date: Mapped[date] = mapped_column(
        Date,
        primary_key=True,
    )

    scope: Mapped[str] = mapped_column(
        String(20),
        primary_key=True,
    )

    scope_id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    operation: Mapped[str] = mapped_column(
        String(50),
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
