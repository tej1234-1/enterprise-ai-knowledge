
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
    require_admin,
)

from backend.schemas.embedding import (
    EmbeddingGenerationResponse,
    EmbeddingStatusResponse,
)

from backend.services.embedding_service import (
    generate_document_embeddings,
    get_embedding_status,
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Embeddings"],
)


@router.post(
    "/{document_id}/embed",
    response_model=EmbeddingGenerationResponse,
)
def embed_document(
    document_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):

    return generate_document_embeddings(
        document_id,
        current_user,
        db,
    )


@router.get(
    "/{document_id}/embedding-status",
    response_model=EmbeddingStatusResponse,
)
def embedding_status(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return get_embedding_status(
        document_id,
        current_user,
        db,
    )
