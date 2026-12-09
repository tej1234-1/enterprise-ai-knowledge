
from pydantic import BaseModel


class EmbeddingGenerationResponse(BaseModel):

    message: str
    document_id: int
    total_chunks: int
    generated_embeddings: int
    skipped_chunks: int
    model: str
    dimensions: int


class EmbeddingStatusResponse(BaseModel):

    document_id: int
    total_chunks: int
    embedded_chunks: int
    pending_chunks: int
    progress_percentage: float
    is_ready: bool
