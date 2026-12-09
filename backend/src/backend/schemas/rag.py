
from pydantic import BaseModel, Field, field_validator


class RAGRequest(BaseModel):

    question: str = Field(
        min_length=2,
        max_length=1000,
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
    )

    min_similarity: float = Field(
        default=0.25,
        ge=0.0,
        le=1.0,
    )

    document_id: int | None = Field(
        default=None,
        gt=0,
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:

        value = value.strip()

        if len(value) < 2:

            raise ValueError(
                "Question must contain at least two characters"
            )

        return value


class RAGSource(BaseModel):

    source_id: str
    chunk_id: int
    document_id: int
    filename: str
    page_number: int | None
    chunk_index: int
    content: str
    similarity_score: float

    excerpt: str
    file_url: str
    page_url: str


class RAGResponse(BaseModel):

    question: str
    answer: str
    model: str

    sources: list[RAGSource]

    total_sources: int
    retrieved_sources: int
    context_sources: int

    has_context: bool

    citations_valid: bool
    citation_count: int

    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

    retrieval_time_ms: float
    generation_time_ms: float
    total_time_ms: float
