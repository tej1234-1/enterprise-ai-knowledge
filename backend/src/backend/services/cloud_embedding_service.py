
import math
import logging

import httpx

from fastapi import HTTPException

from backend.core.config import settings


logger = logging.getLogger(__name__)

GEMINI_BASE_URL = (
    "https://generativelanguage.googleapis.com/v1beta"
)


def normalize_embedding(
    embedding: list[float],
) -> list[float]:

    if len(embedding) != settings.GEMINI_EMBEDDING_DIMENSIONS:
        raise ValueError("Unexpected embedding dimensions")

    if not all(math.isfinite(value) for value in embedding):
        raise ValueError("Invalid embedding values")

    magnitude = math.sqrt(
        sum(value * value for value in embedding)
    )

    if magnitude == 0 or not math.isfinite(magnitude):
        raise ValueError("Invalid embedding magnitude")

    return [
        value / magnitude
        for value in embedding
    ]


def generate_cloud_embeddings(
    texts: list[str],
    task_type: str = "RETRIEVAL_DOCUMENT",
) -> list[list[float]]:

    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError("Empty text cannot be embedded")

    if task_type not in {
        "RETRIEVAL_DOCUMENT",
        "RETRIEVAL_QUERY",
    }:
        raise ValueError("Unsupported embedding task")

    if not settings.GEMINI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Cloud embedding provider is not configured",
        )

    model = (
        f"models/{settings.GEMINI_EMBEDDING_MODEL}"
    )

    url = (
        f"{GEMINI_BASE_URL}/{model}"
        ":batchEmbedContents"
    )

    requests = [
        {
            "model": model,
            "content": {
                "parts": [
                    {"text": text}
                ]
            },
            "taskType": task_type,
            "outputDimensionality": (
                settings.GEMINI_EMBEDDING_DIMENSIONS
            ),
        }
        for text in texts
    ]

    try:

        with httpx.Client(
            timeout=settings.GEMINI_TIMEOUT,
            follow_redirects=False,
        ) as client:

            response = client.post(
                url,
                headers={
                    "x-goog-api-key": (
                        settings.GEMINI_API_KEY
                    ),
                    "Content-Type": "application/json",
                },
                json={
                    "requests": requests
                },
            )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Embedding provider timed out",
        ) from None

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Embedding provider unavailable",
        ) from None

    if response.status_code == 429:
        raise HTTPException(
            status_code=429,
            detail="Cloud embedding quota exceeded",
        )

    if not response.is_success:

        logger.warning(
            "Gemini embedding request failed: %s",
            response.status_code,
        )

        raise HTTPException(
            status_code=502,
            detail="Cloud embedding request failed",
        )

    try:

        data = response.json()

        embeddings = data["embeddings"]

        if len(embeddings) != len(texts):
            raise ValueError(
                "Unexpected number of embeddings"
            )

        return [
            normalize_embedding(item["values"])
            for item in embeddings
        ]

    except (KeyError, TypeError, ValueError):

        raise HTTPException(
            status_code=502,
            detail="Invalid embedding provider response",
        ) from None
