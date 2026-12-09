
import json

import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient

from backend.main import app
from backend.schemas.rag import RAGRequest
from backend.core.sse import create_sse_event


client = TestClient(app)


def test_valid_rag_request():
    request = RAGRequest(
        question="What is the company security policy?"
    )

    assert request.question == (
        "What is the company security policy?"
    )


def test_rag_default_parameters():
    request = RAGRequest(
        question="Explain the company policy"
    )

    assert request.top_k == 5
    assert request.min_similarity == 0.25
    assert request.document_id is None


def test_rag_rejects_empty_question():
    with pytest.raises(ValidationError):
        RAGRequest(question="")


def test_rag_rejects_short_question():
    with pytest.raises(ValidationError):
        RAGRequest(question="a")


def test_rag_rejects_long_question():
    with pytest.raises(ValidationError):
        RAGRequest(question="a" * 1001)


def test_rag_rejects_zero_top_k():
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Company policy",
            top_k=0,
        )


def test_rag_rejects_excessive_top_k():
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Company policy",
            top_k=11,
        )


def test_rag_rejects_negative_similarity():
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Company policy",
            min_similarity=-0.1,
        )


def test_rag_rejects_similarity_above_one():
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Company policy",
            min_similarity=1.1,
        )


def test_rag_accepts_document_filter():
    request = RAGRequest(
        question="Company policy",
        document_id=10,
    )

    assert request.document_id == 10


def test_rag_rejects_invalid_document_id():
    with pytest.raises(ValidationError):
        RAGRequest(
            question="Company policy",
            document_id=0,
        )


def test_sse_event_format():
    result = create_sse_event(
        "token",
        {"content": "Hello"},
    )

    assert result.startswith("event: token\n")
    assert result.endswith("\n\n")


def test_sse_event_contains_valid_json():
    result = create_sse_event(
        "done",
        {"answer": "Company policy [S1]"},
    )

    data_line = result.splitlines()[1]
    payload = json.loads(data_line.removeprefix("data: "))

    assert payload["answer"] == "Company policy [S1]"


def test_sse_preserves_unicode():
    result = create_sse_event(
        "token",
        {"content": "Knowledge AI ₹"},
    )

    assert "₹" in result


def test_sse_error_event():
    result = create_sse_event(
        "error",
        {
            "message": "AI service unavailable",
            "status_code": 503,
        },
    )

    assert result.startswith("event: error\n")

    payload = json.loads(
        result.splitlines()[1].removeprefix("data: ")
    )

    assert payload["status_code"] == 503


def test_rag_ask_requires_authentication():
    response = client.post(
        "/api/v1/rag/ask",
        json={"question": "Explain company policy"},
    )

    assert response.status_code == 401


def test_rag_stream_requires_authentication():
    response = client.post(
        "/api/v1/rag/stream",
        json={"question": "Explain company policy"},
    )

    assert response.status_code == 401


def test_llm_health_requires_authentication():
    response = client.get("/api/v1/llm/health")

    assert response.status_code == 401


def test_llm_generation_requires_authentication():
    response = client.post(
        "/api/v1/llm/generate",
        json={"prompt": "Hello"},
    )

    assert response.status_code == 401
