
from ipaddress import ip_address

from fastapi import (
    APIRouter,
    Depends,
    Request,
)

from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
    require_admin,
)

from backend.schemas.auth import (
    OrganizationRegister,
    LoginRequest,
    RegisterResponse,
    TokenResponse,
    UserResponse,
)

from backend.services.auth_service import (
    register_organization,
    login_user,
)

from backend.services.auth_rate_limit_service import (
    reserve_registration_attempt,
    reserve_login_attempt,
)


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


def get_client_ip(request: Request) -> str:

    if request.client is None:
        return "unknown"

    try:

        address = ip_address(request.client.host)

        if address.version == 6 and address.ipv4_mapped:
            return str(address.ipv4_mapped)

        return str(address)

    except ValueError:

        return "unknown"


@router.post(
    "/register",
    status_code=201,
    response_model=RegisterResponse,
)
def register(
    data: OrganizationRegister,
    request: Request,
    db: Session = Depends(get_db),
):

    reserve_registration_attempt(
        client_ip=get_client_ip(request),
    )

    return register_organization(data, db)


@router.post(
    "/login",
    response_model=TokenResponse,
)
def login(
    data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):

    reserve_login_attempt(
        client_ip=get_client_ip(request),
        email=data.email,
    )

    return login_user(data, db)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_profile(
    current_user: User = Depends(get_current_user),
):

    return current_user


@router.get("/admin")
def admin_dashboard(
    current_user: User = Depends(require_admin),
):

    return {
        "message": "Administrator access granted",
        "user_id": current_user.id,
        "organization_id": current_user.organization_id,
        "role": current_user.role,
    }
