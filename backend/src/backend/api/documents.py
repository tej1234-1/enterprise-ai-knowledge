from backend.services.document_service import get_document_file
from backend.schemas.chunk import (
    ChunkResponse,
    ChunkGenerationResponse
)

from backend.services.chunking_service import (
    generate_document_chunks,
    list_document_chunks
)
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    Query
)

from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
    require_admin
)

from backend.schemas.document import (
    DocumentResponse,
    DocumentUploadResponse,
    DocumentProcessResponse,
    DocumentListResponse,
    DocumentTextResponse,
    DocumentDeleteResponse
)

from backend.services.document_service import (
    upload_document,
    list_documents,
    get_document,
    get_document_text,
    delete_document
)

from backend.services.processing_service import (
    process_document
)


router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    status_code=201,
    response_model=DocumentUploadResponse
)
def upload(
    file: UploadFile = File(...),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    return upload_document(
        file,
        current_user,
        db
    )


@router.post(
    "/{document_id}/process",
    response_model=DocumentProcessResponse
)
def process(
    document_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    return process_document(
        document_id,
        current_user,
        db
    )


@router.get(
    "",
    response_model=DocumentListResponse
)
def list_all(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return list_documents(
        current_user,
        db,
        skip,
        limit
    )


@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def retrieve(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return get_document(
        document_id,
        current_user,
        db
    )


@router.get(
    "/{document_id}/text",
    response_model=DocumentTextResponse
)
def retrieve_text(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return get_document_text(
        document_id,
        current_user,
        db
    )


@router.delete(
    "/{document_id}",
    response_model=DocumentDeleteResponse
)
def delete(
    document_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    return delete_document(
        document_id,
        current_user,
        db
    )
@router.post(
    "/{document_id}/chunk",
    response_model=ChunkGenerationResponse
)
def generate_chunks(
    document_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):

    return generate_document_chunks(
        document_id,
        current_user,
        db
    )


@router.get(
    "/{document_id}/chunks",
    response_model=list[ChunkResponse]
)
def retrieve_chunks(
    document_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return list_document_chunks(
        document_id,
        current_user,
        db,
        skip,
        limit
    )

@router.get("/{document_id}/file")
def retrieve_file(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return get_document_file(
        document_id,
        current_user,
        db,
    )
