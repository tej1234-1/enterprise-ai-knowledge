from fastapi.responses import FileResponse
from backend.core.config import settings
import logging

from pathlib import Path

from fastapi import UploadFile, HTTPException

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.models.document import Document
from backend.models.user import User

from backend.services.storage_service import (
    save_uploaded_file
)


logger = logging.getLogger(__name__)


def upload_document(
    file: UploadFile,
    current_user: User,
    db: Session
):

    file_data = save_uploaded_file(
        file,
        current_user.organization_id
    )

    document = Document(
        organization_id=current_user.organization_id,
        uploaded_by=current_user.id,
        filename=file_data["filename"],
        storage_path=file_data["storage_path"],
        content_type=file_data["content_type"],
        file_size=file_data["file_size"],
        status="pending"
    )

    try:
        db.add(document)
        db.commit()

    except Exception:
        db.rollback()

        Path(
            file_data["storage_path"]
        ).unlink(missing_ok=True)

        raise

    db.refresh(document)

    return {
        "message": "Document uploaded successfully",
        "document": document
    }


def list_documents(
    current_user: User,
    db: Session,
    skip: int = 0,
    limit: int = 20
):

    documents = db.scalars(
        select(Document)
        .where(
            Document.organization_id
            == current_user.organization_id
        )
        .order_by(Document.id.desc())
        .offset(skip)
        .limit(limit)
    ).all()

    total = db.scalar(
        select(func.count(Document.id))
        .where(
            Document.organization_id
            == current_user.organization_id
        )
    )

    return {
        "total": total,
        "documents": documents
    }


def get_document(
    document_id: int,
    current_user: User,
    db: Session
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

    return document


def get_document_text(
    document_id: int,
    current_user: User,
    db: Session
):

    document = get_document(
        document_id,
        current_user,
        db
    )

    if (
        document.status != "completed"
        or not document.extracted_text
    ):

        raise HTTPException(
            status_code=409,
            detail="Document text is not available"
        )

    return {
        "document_id": document.id,
        "filename": document.filename,
        "page_count": document.page_count,
        "character_count": len(
            document.extracted_text
        ),
        "extracted_text": document.extracted_text
    }


def delete_document(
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

    if document.status == "processing":

        raise HTTPException(
            status_code=409,
            detail="Cannot delete a processing document"
        )

    storage_path = Path(document.storage_path)

    try:
        db.delete(document)
        db.commit()

    except Exception:
        db.rollback()
        raise

    try:
        storage_path.unlink(missing_ok=True)

    except OSError:
        logger.exception(
            "Failed to remove file for document %s",
            document_id
        )

    return {
        "message": "Document deleted successfully",
        "document_id": document_id
    }

def get_document_file(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = get_document(
        document_id,
        current_user,
        db,
    )

    file_path = Path(
        document.storage_path
    ).resolve()

    organization_folder = (
        settings.upload_path
        / str(current_user.organization_id)
    ).resolve()

    # Prevent access outside organization storage

    if not file_path.is_relative_to(
        organization_folder
    ):

        raise HTTPException(
            status_code=404,
            detail="Document file not found",
        )

    if not file_path.is_file():

        raise HTTPException(
            status_code=404,
            detail="Document file not found",
        )

    is_pdf = (
        document.content_type
        == "application/pdf"
    )

    return FileResponse(
        path=file_path,
        media_type=document.content_type,
        filename=document.filename,
        content_disposition_type=(
            "inline"
            if is_pdf
            else "attachment"
        ),
        headers={
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
