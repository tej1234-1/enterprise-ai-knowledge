
from pydantic import BaseModel, Field, field_validator


class LLMRequest(BaseModel):

    prompt: str = Field(
        min_length=2,
        max_length=4000,
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value: str) -> str:

        value = value.strip()

        if len(value) < 2:

            raise ValueError(
                "Prompt must contain at least two characters"
            )

        return value


class LLMResponse(BaseModel):

    model: str
    answer: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    generation_time_ms: float


class LLMHealthResponse(BaseModel):

    status: str
    provider: str
    model: str
    model_available: bool
