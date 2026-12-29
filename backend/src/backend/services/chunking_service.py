from fastapi import HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from backend.core.config import APP_ENV

from backend.services.quota_service import (
    CLOUD_MAX_CHUNKS_PER_DOCUMENT,
)

from backend.models.document import Document
from backend.models.document_chunk import DocumentChunk
from backend.models.user import User
from backend.services.extraction_service import (
    extract_stored_document,
)

DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200


def split_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap")

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:

        end = min(start + chunk_size, text_length)

        if end < text_length:

            boundary = text.rfind(
                " ",
                start + chunk_size // 2,
                end
            )

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = max(end - overlap, start + 1)

        if overlap > 0:

            boundary = text.find(" ", next_start, end)

            if boundary != -1:
                next_start = boundary + 1

        start = next_start

    return chunks


def generate_document_chunks(
    document_id: int,
    current_user: User,
    db: Session
):

    document = db.scalar(
        select(Document)
        .where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id
        )
        .with_for_update()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if document.status != "completed":
        raise HTTPException(
            status_code=409,
            detail="Document must be processed first"
        )

    try:

                extracted_data = extract_stored_document(
            storage_path=document.storage_path,
            organization_id=current_user.organization_id,
        )

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=422,
            detail="Unable to read document for chunking"
        )

    chunk_records = []
    chunk_index = 0

    if extracted_data["pages"]:

        for page in extracted_data["pages"]:

            page_chunks = split_text(page["text"])

            for content in page_chunks:

                chunk_records.append(
                    DocumentChunk(
                        document_id=document.id,
                        organization_id=document.organization_id,
                        chunk_index=chunk_index,
                        page_number=page["page_number"],
                        content=content,
                        character_count=len(content)
                    )
                )

                chunk_index += 1

    else:

        text_chunks = split_text(
            extracted_data["text"]
        )

        for content in text_chunks:

            chunk_records.append(
                DocumentChunk(
                    document_id=document.id,
                    organization_id=document.organization_id,
                    chunk_index=chunk_index,
                    page_number=None,
                    content=content,
                    character_count=len(content)
                )
            )

            chunk_index += 1

    if (
        APP_ENV == "cloud"
        and len(chunk_records) > CLOUD_MAX_CHUNKS_PER_DOCUMENT
    ):
        db.rollback()

        raise HTTPException(
            status_code=422,
            detail=(
                "Document exceeds the cloud limit of "
                f"{CLOUD_MAX_CHUNKS_PER_DOCUMENT} chunks. "
                "Please upload a smaller document."
            ),
        )

    if not chunk_records:

        db.rollback()

        raise HTTPException(
            status_code=422,
            detail="No chunks could be generated"
        )

    try:

        db.execute(
            delete(DocumentChunk).where(
                DocumentChunk.document_id == document.id,
                DocumentChunk.organization_id
                == current_user.organization_id
            )
        )

        db.add_all(chunk_records)

        db.commit()

    except Exception:

        db.rollback()
        raise

    return {
        "message": "Document chunks generated successfully",
        "document_id": document.id,
        "total_chunks": len(chunk_records),
        "chunk_size": DEFAULT_CHUNK_SIZE,
        "chunk_overlap": DEFAULT_CHUNK_OVERLAP
    }


def list_document_chunks(
    document_id: int,
    current_user: User,
    db: Session,
    skip: int = 0,
    limit: int = 20
):

    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id
        )
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    chunks = db.scalars(
        select(DocumentChunk)
        .where(
            DocumentChunk.document_id == document_id,
            DocumentChunk.organization_id
            == current_user.organization_id
        )
        .order_by(DocumentChunk.chunk_index)
        .offset(skip)
        .limit(limit)
    ).all()

    return chunks