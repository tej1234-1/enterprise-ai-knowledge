from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):

    id: int
    organization_id: int
    uploaded_by: int
    filename: str
    content_type: str
    file_size: int

    status: Literal[
        "pending",
        "processing",
        "completed",
        "failed"
    ]

    page_count: int | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class DocumentUploadResponse(BaseModel):

    message: str
    document: DocumentResponse


class DocumentDeleteResponse(BaseModel):

    message: str
    document_id: int


class DocumentProcessResponse(BaseModel):

    message: str
    document: DocumentResponse
    character_count: int
class DocumentListResponse(BaseModel):

    total: int
    documents: list[DocumentResponse]


class DocumentTextResponse(BaseModel):

    document_id: int
    filename: str
    page_count: int | None
    character_count: int
    extracted_text: str