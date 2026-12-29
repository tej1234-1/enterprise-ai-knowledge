
import logging

from fastapi import HTTPException

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from backend.models.document import Document
from backend.models.user import User

from backend.services.extraction_service import (
    extract_stored_document,
)


logger = logging.getLogger(__name__)


def process_document(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id,
        )
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    result = db.execute(
        update(Document)
        .where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id,
            Document.status.in_([
                "pending",
                "failed",
            ]),
        )
        .values(
            status="processing",
            error_message=None,
        )
    )

    if result.rowcount != 1:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail=(
                "Document is already processing "
                "or completed"
            ),
        )

    db.commit()

    try:

        extracted_data = extract_stored_document(
            storage_path=document.storage_path,
            organization_id=current_user.organization_id,
        )

        document.extracted_text = extracted_data["text"]

        document.page_count = extracted_data["page_count"]

        document.status = "completed"

        document.error_message = None

        db.commit()

    except Exception:

        db.rollback()

        logger.exception(
            "Document processing failed: %s",
            document_id,
        )

        document.status = "failed"

        document.error_message = (
            "Unable to extract document text"
        )

        db.commit()

        raise HTTPException(
            status_code=422,
            detail="Document text extraction failed",
        ) from None

    db.refresh(document)

    return {
        "message": "Document processed successfully",
        "document": document,
        "character_count": len(
            extracted_data["text"]
        ),
    }
