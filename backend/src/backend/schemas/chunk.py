from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ChunkResponse(BaseModel):

    id: int
    document_id: int
    organization_id: int
    chunk_index: int
    page_number: int | None
    content: str
    character_count: int
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ChunkGenerationResponse(BaseModel):

    message: str
    document_id: int
    total_chunks: int
    chunk_size: int
    chunk_overlap: int