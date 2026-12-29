from fastapi import HTTPException
from sqlalchemy import select, func, text
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.core.config import APP_ENV

from backend.services.auth_rate_limit_service import (
    CLOUD_MAX_ORGANIZATIONS,
)

from backend.models.organization import Organization
from backend.models.user import User

from backend.schemas.auth import (
    OrganizationRegister,
    LoginRequest
)

from backend.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


REGISTRATION_LOCK_ID = 410204


def register_organization(
    data: OrganizationRegister,
    db: Session
):
    email = data.email.lower()

    if APP_ENV == "cloud":

        db.execute(
            text(
                "SELECT pg_advisory_xact_lock(:lock_id)"
            ),
            {"lock_id": REGISTRATION_LOCK_ID},
        )

        organization_count = db.scalar(
            select(func.count()).select_from(Organization)
        )

        if organization_count >= CLOUD_MAX_ORGANIZATIONS:

            db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Public demo workspace capacity reached.",
            )

    existing_user = db.scalar(
        select(User).where(User.email == email)
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    existing_org = db.scalar(
        select(Organization).where(
            Organization.slug == data.organization_slug
        )
    )

    if existing_org:
        raise HTTPException(
            status_code=409,
            detail="Organization slug already exists"
        )

    try:
        organization = Organization(
            name=data.organization_name,
            slug=data.organization_slug
        )

        db.add(organization)
        db.flush()

        user = User(
            organization_id=organization.id,
            name=data.name,
            email=email,
            hashed_password=hash_password(data.password),
            role="admin",
            is_active=True
        )

        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Registration conflicts with existing data"
        )

    return {
        "message": "Organization registered successfully",
        "user": user
    }


def login_user(data: LoginRequest, db: Session):
    user = db.scalar(
        select(User).where(
            User.email == data.email.lower()
        )
    )

    if (
        user is None
        or not verify_password(
            data.password,
            user.hashed_password
        )
        or not user.is_active
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = create_access_token(user.id)

    return {
        "access_token": token,
        "token_type": "bearer"
    }