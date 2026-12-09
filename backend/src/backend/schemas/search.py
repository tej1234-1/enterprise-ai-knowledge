
from pydantic import BaseModel, Field, field_validator


class SearchRequest(BaseModel):

    query: str = Field(
        min_length=2,
        max_length=1000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
    )

    min_similarity: float = Field(
        default=0.2,
        ge=0.0,
        le=1.0,
    )

    document_id: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("query")
    @classmethod
    def validate_query(cls, value: str) -> str:

        value = value.strip()

        if len(value) < 2:
            raise ValueError(
                "Search query must contain at least two characters"
            )

        return value


class SearchResult(BaseModel):

    chunk_id: int
    document_id: int
    filename: str
    chunk_index: int
    page_number: int | None
    content: str
    similarity_score: float


class SearchResponse(BaseModel):

    query: str
    total_results: int
    search_time_ms: float
    embedding_model: str
    results: list[SearchResult]
