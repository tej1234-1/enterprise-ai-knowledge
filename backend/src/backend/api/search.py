
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
)

from backend.schemas.search import (
    SearchRequest,
    SearchResponse,
)

from backend.services.search_service import (
    semantic_search,
)


router = APIRouter(
    prefix="/api/v1/search",
    tags=["Semantic Search"],
)


@router.post(
    "",
    response_model=SearchResponse,
)
def search_documents(
    data: SearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return semantic_search(
        data,
        current_user,
        db,
    )
