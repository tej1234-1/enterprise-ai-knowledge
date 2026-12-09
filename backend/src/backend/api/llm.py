
from fastapi import APIRouter, Depends

from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
    require_admin,
)

from backend.schemas.llm import (
    LLMRequest,
    LLMResponse,
    LLMHealthResponse,
)

from backend.services.llm_service import (
    generate_answer,
    get_llm_health,
)


router = APIRouter(
    prefix="/api/v1/llm",
    tags=["Local AI"],
)


@router.get(
    "/health",
    response_model=LLMHealthResponse,
)
def llm_health(
    current_user: User = Depends(get_current_user),
):

    return get_llm_health()


@router.post(
    "/generate",
    response_model=LLMResponse,
)
def generate(
    data: LLMRequest,
    current_user: User = Depends(require_admin),
):

    return generate_answer(data.prompt)
