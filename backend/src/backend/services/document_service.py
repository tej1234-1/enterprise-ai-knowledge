
import logging

from pathlib import Path
from urllib.parse import quote

from fastapi import UploadFile, HTTPException
from fastapi.responses import FileResponse, Response

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.core.config import APP_ENV, settings

from backend.models.document import Document
from backend.models.user import User
from backend.models.organization import Organization

from backend.services.quota_service import (
    CLOUD_MAX_DOCUMENTS_PER_ORGANIZATION,
)

from backend.services.storage_service import (
    save_uploaded_file,
    remove_stored_file,
    validate_cloud_object_path,
)

from backend.services.cloud_storage_service import (
    download_cloud_file,
)


logger = logging.getLogger(__name__)


def upload_document(
    file: UploadFile,
    current_user: User,
    db: Session,
):

    if APP_ENV == "cloud":

        organization = db.scalar(
            select(Organization)
            .where(
                Organization.id
                == current_user.organization_id
            )
            .with_for_update()
        )

        if organization is None:
            db.rollback()

            raise HTTPException(
                status_code=404,
                detail="Organization not found",
            )

        document_count = db.scalar(
            select(func.count(Document.id))
            .where(
                Document.organization_id
                == current_user.organization_id
            )
        )

        if document_count >= CLOUD_MAX_DOCUMENTS_PER_ORGANIZATION:
            db.rollback()

            raise HTTPException(
                status_code=409,
                detail=(
                    "Cloud workspace document limit reached. "
                    "Delete an existing document before uploading."
                ),
            )

    file_data = save_uploaded_file(
        file,
        current_user.organization_id,
    )

    document = Document(
        organization_id=current_user.organization_id,
        uploaded_by=current_user.id,
        filename=file_data["filename"],
        storage_path=file_data["storage_path"],
        content_type=file_data["content_type"],
        file_size=file_data["file_size"],
        status="pending",
    )

    try:
        db.add(document)
        db.commit()

    except Exception:
        db.rollback()

        try:
            remove_stored_file(
                storage_path=file_data["storage_path"],
                organization_id=current_user.organization_id,
            )

        except Exception:
            logger.exception(
                "Failed to clean up uploaded document"
            )

        raise

    db.refresh(document)

    return {
        "message": "Document uploaded successfully",
        "document": document,
    }


def list_documents(
    current_user: User,
    db: Session,
    skip: int = 0,
    limit: int = 20,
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
        "documents": documents,
    }


def get_document(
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

    return document


def get_document_text(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = get_document(
        document_id,
        current_user,
        db,
    )

    if (
        document.status != "completed"
        or not document.extracted_text
    ):
        raise HTTPException(
            status_code=409,
            detail="Document text is not available",
        )

    return {
        "document_id": document.id,
        "filename": document.filename,
        "page_count": document.page_count,
        "character_count": len(
            document.extracted_text
        ),
        "extracted_text": document.extracted_text,
    }


def delete_document(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = db.scalar(
        select(Document)
        .where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id,
        )
        .with_for_update()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.status == "processing":
        raise HTTPException(
            status_code=409,
            detail="Cannot delete a processing document",
        )

    storage_path = document.storage_path
    organization_id = current_user.organization_id

    try:
        db.delete(document)
        db.commit()

    except Exception:
        db.rollback()
        raise

    try:
        remove_stored_file(
            storage_path=storage_path,
            organization_id=organization_id,
        )

    except Exception:
        logger.exception(
            "Failed to remove file for document %s",
            document_id,
        )

        return {
            "message": (
                "Document deleted, but storage "
                "cleanup failed"
            ),
            "document_id": document_id,
        }

    return {
        "message": "Document deleted successfully",
        "document_id": document_id,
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

    is_pdf = (
        document.content_type
        == "application/pdf"
    )

    disposition = (
        "inline" if is_pdf else "attachment"
    )

    headers = {
        "Cache-Control": "private, no-store",
        "X-Content-Type-Options": "nosniff",
    }

    if APP_ENV == "cloud":

        object_path = validate_cloud_object_path(
            document.storage_path,
            current_user.organization_id,
        )

        file_data = download_cloud_file(
            object_path
        )

        if len(file_data) > settings.max_upload_size:
            raise HTTPException(
                status_code=413,
                detail="Stored document exceeds size limit",
            )

        encoded_filename = quote(
            document.filename,
            safe="",
        )

        headers["Content-Disposition"] = (
            f"{disposition}; "
            f"filename*=UTF-8''{encoded_filename}"
        )

        return Response(
            content=file_data,
            media_type=document.content_type,
            headers=headers,
        )

    file_path = Path(
        document.storage_path
    ).resolve()

    organization_folder = (
        settings.upload_path
        / str(current_user.organization_id)
    ).resolve()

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

    return FileResponse(
        path=file_path,
        media_type=document.content_type,
        filename=document.filename,
        content_disposition_type=disposition,
        headers=headers,
    )
