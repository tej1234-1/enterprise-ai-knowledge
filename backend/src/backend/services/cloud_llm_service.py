
import logging
import json

from time import perf_counter

import httpx

from fastapi import HTTPException

from backend.core.config import settings


logger = logging.getLogger(__name__)

GROQ_BASE_URL = "https://api.groq.com/openai/v1"


def get_groq_headers():

    if not settings.GROQ_API_KEY:

        raise HTTPException(
            status_code=503,
            detail="Cloud AI provider is not configured",
        )

    return {
        "Authorization": (
            f"Bearer {settings.GROQ_API_KEY}"
        ),
        "Content-Type": "application/json",
    }


def get_groq_client():

    return httpx.Client(
        timeout=httpx.Timeout(
            settings.GROQ_TIMEOUT,
            connect=10.0,
        ),
        follow_redirects=False,
    )


def check_groq_response(response):

    if response.is_success:
        return

    logger.warning(
        "Groq request failed: HTTP %s",
        response.status_code,
    )

    if response.status_code == 429:

        raise HTTPException(
            status_code=429,
            detail="Cloud AI quota exceeded. Please try again later.",
        )

    if response.status_code in {401, 403, 404}:

        raise HTTPException(
            status_code=503,
            detail="Cloud AI provider or model unavailable",
        )

    raise HTTPException(
        status_code=502,
        detail="Cloud AI generation failed",
    )


def get_cloud_llm_health():

    try:

        with get_groq_client() as client:

            response = client.get(
                f"{GROQ_BASE_URL}/models",
                headers=get_groq_headers(),
                timeout=10.0,
            )

            check_groq_response(response)

            data = response.json()

        models = [
            model.get("id")
            for model in data.get("data", [])
        ]

        model_available = (
            settings.GROQ_MODEL in models
        )

        return {
            "status": (
                "healthy"
                if model_available
                else "model_missing"
            ),
            "provider": "groq",
            "model": settings.GROQ_MODEL,
            "model_available": model_available,
        }

    except (
        HTTPException,
        httpx.HTTPError,
        ValueError,
        TypeError,
    ):

        return {
            "status": "unavailable",
            "provider": "groq",
            "model": settings.GROQ_MODEL,
            "model_available": False,
        }


def build_groq_payload(
    prompt: str,
    system_prompt: str,
    stream: bool = False,
):

    if not prompt.strip():

        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty",
        )

    if not settings.GROQ_MODEL:

        raise HTTPException(
            status_code=503,
            detail="Cloud AI model is not configured",
        )

    return {
        "model": settings.GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "temperature": settings.GROQ_TEMPERATURE,
        "max_completion_tokens": settings.GROQ_MAX_TOKENS,
        "stream": stream,
    }


def generate_cloud_answer(
    prompt: str,
    system_prompt: str,
):

    payload = build_groq_payload(
        prompt,
        system_prompt,
    )

    start_time = perf_counter()

    try:

        with get_groq_client() as client:

            response = client.post(
                f"{GROQ_BASE_URL}/chat/completions",
                headers=get_groq_headers(),
                json=payload,
            )

            check_groq_response(response)

            result = response.json()

        answer = (
            result["choices"][0]["message"]["content"]
            or ""
        ).strip()

        if not answer:

            raise HTTPException(
                status_code=502,
                detail="Cloud AI returned an empty answer",
            )

        usage = result.get("usage") or {}

        prompt_tokens = usage.get(
            "prompt_tokens", 0
        ) or 0

        completion_tokens = usage.get(
            "completion_tokens", 0
        ) or 0

        return {
            "model": result.get(
                "model",
                settings.GROQ_MODEL,
            ),
            "answer": answer,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": (
                prompt_tokens + completion_tokens
            ),
            "generation_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2,
            ),
        }

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Cloud AI response timed out",
        ) from None

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Cloud AI provider unavailable",
        ) from None

    except (
        ValueError,
        KeyError,
        IndexError,
        TypeError,
        AttributeError,
    ):

        raise HTTPException(
            status_code=502,
            detail="Invalid cloud AI response",
        ) from None


def stream_cloud_answer(
    prompt: str,
    system_prompt: str,
):

    payload = build_groq_payload(
        prompt,
        system_prompt,
        stream=True,
    )

    start_time = perf_counter()

    prompt_tokens = 0
    completion_tokens = 0
    model = settings.GROQ_MODEL

    received_content = False
    stream_finished = False

    try:

        with get_groq_client() as client:

            with client.stream(
                "POST",
                f"{GROQ_BASE_URL}/chat/completions",
                headers=get_groq_headers(),
                json=payload,
            ) as response:

                check_groq_response(response)

                for line in response.iter_lines():

                    if not line.startswith("data:"):
                        continue

                    raw_data = line[5:].strip()

                    if raw_data == "[DONE]":

                        stream_finished = True
                        break

                    if not raw_data:
                        continue

                    data = json.loads(raw_data)

                    if data.get("error"):

                        raise HTTPException(
                            status_code=502,
                            detail="Cloud AI streaming failed",
                        )

                    model = data.get(
                        "model",
                        model,
                    )

                    usage = (
                        data.get("usage")
                        or (data.get("x_groq") or {}).get("usage")
                        or {}
                    )

                    prompt_tokens = usage.get(
                        "prompt_tokens",
                        prompt_tokens,
                    ) or 0

                    completion_tokens = usage.get(
                        "completion_tokens",
                        completion_tokens,
                    ) or 0

                    for choice in data.get("choices", []):

                        delta = choice.get("delta") or {}

                        token = delta.get("content")

                        if token:

                            received_content = True

                            yield {
                                "type": "token",
                                "content": token,
                            }

        if not stream_finished:

            raise HTTPException(
                status_code=502,
                detail="Cloud AI stream ended unexpectedly",
            )

        if not received_content:

            raise HTTPException(
                status_code=502,
                detail="Cloud AI returned an empty answer",
            )

        yield {
            "type": "done",
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": (
                prompt_tokens + completion_tokens
            ),
            "generation_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2,
            ),
        }

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Cloud AI streaming timed out",
        ) from None

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Cloud AI provider unavailable",
        ) from None

    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
    ):

        raise HTTPException(
            status_code=502,
            detail="Invalid cloud AI streaming response",
        ) from None
