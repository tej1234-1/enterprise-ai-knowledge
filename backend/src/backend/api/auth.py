from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
    require_admin
)

from backend.schemas.auth import (
    OrganizationRegister,
    LoginRequest,
    RegisterResponse,
    TokenResponse,
    UserResponse
)

from backend.services.auth_service import (
    register_organization,
    login_user
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    status_code=201,
    response_model=RegisterResponse
)
def register(
    data: OrganizationRegister,
    db: Session = Depends(get_db)
):
    return register_organization(data, db)


@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    return login_user(data, db)


@router.get(
    "/me",
    response_model=UserResponse
)
def get_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


@router.get("/admin")
def admin_dashboard(
    current_user: User = Depends(require_admin)
):
    return {
        "message": "Administrator access granted",
        "user_id": current_user.id,
        "organization_id": current_user.organization_id,
        "role": current_user.role
    }