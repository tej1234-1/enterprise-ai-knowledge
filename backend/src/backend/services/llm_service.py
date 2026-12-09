import json

from collections.abc import Iterator
import logging

from threading import BoundedSemaphore
from time import perf_counter

import httpx

from fastapi import HTTPException

from backend.core.config import settings


logger = logging.getLogger(__name__)

generation_slots = BoundedSemaphore(1)

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful enterprise AI assistant. "
    "Provide clear, accurate and concise answers. "
    "If you do not know something, say so. "
    "Do not invent information."
)


def get_llm_health():

    try:

        with httpx.Client(
            timeout=5.0,
            trust_env=False,
        ) as client:

            response = client.get(
                f"{settings.OLLAMA_BASE_URL}/api/tags"
            )

            response.raise_for_status()

            data = response.json()

        models = [
            model.get("name")
            for model in data.get("models", [])
        ]

        model_available = (
            settings.OLLAMA_MODEL in models
        )

        return {
            "status": (
                "healthy"
                if model_available
                else "model_missing"
            ),
            "provider": "ollama",
            "model": settings.OLLAMA_MODEL,
            "model_available": model_available,
        }

    except (httpx.HTTPError, ValueError):

        return {
            "status": "unavailable",
            "provider": "ollama",
            "model": settings.OLLAMA_MODEL,
            "model_available": False,
        }


def generate_answer(
    prompt: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
):

    if not prompt.strip():

        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty",
        )

    payload = {
        "model": settings.OLLAMA_MODEL,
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
        "stream": False,
        "keep_alive": "5m",
        "options": {
            "temperature": settings.OLLAMA_TEMPERATURE,
            "num_predict": settings.OLLAMA_MAX_TOKENS,
            "num_ctx": settings.OLLAMA_CONTEXT_SIZE,
        },
    }

    if not generation_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="AI model is busy. Please try again.",
        )

    start_time = perf_counter()

    try:

        with httpx.Client(
            timeout=httpx.Timeout(
                settings.OLLAMA_TIMEOUT,
                connect=5.0,
            ),
            trust_env=False,
        ) as client:

            response = client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json=payload,
            )

            response.raise_for_status()

            result = response.json()

        answer = (
            result.get("message", {})
            .get("content", "")
            .strip()
        )

        if not answer:

            raise HTTPException(
                status_code=502,
                detail="AI model returned an empty answer",
            )

        prompt_tokens = result.get(
            "prompt_eval_count", 0
        )

        completion_tokens = result.get(
            "eval_count", 0
        )

        return {
            "model": settings.OLLAMA_MODEL,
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

        logger.exception("Ollama request timed out")

        raise HTTPException(
            status_code=504,
            detail="AI model response timed out",
        )

    except httpx.ConnectError:

        logger.exception("Cannot connect to Ollama")

        raise HTTPException(
            status_code=503,
            detail="Local AI server is unavailable",
        )

    except httpx.HTTPStatusError as exc:

        logger.exception("Ollama returned an error")

        if exc.response.status_code == 404:

            raise HTTPException(
                status_code=503,
                detail="Configured AI model is unavailable",
            )

        raise HTTPException(
            status_code=502,
            detail="Local AI generation failed",
        )

    except (httpx.HTTPError, ValueError):

        logger.exception("LLM communication failed")

        raise HTTPException(
            status_code=502,
            detail="Unable to communicate with AI model",
        )

    finally:

        generation_slots.release()

def stream_answer(
    prompt: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
):

    payload = {
        "model": settings.OLLAMA_MODEL,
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
        "stream": True,
        "keep_alive": "30s",
        "options": {
            "temperature": settings.OLLAMA_TEMPERATURE,
            "num_predict": settings.OLLAMA_MAX_TOKENS,
            "num_ctx": settings.OLLAMA_CONTEXT_SIZE,
        },
    }

    if not generation_slots.acquire(blocking=False):

        raise HTTPException(
            status_code=429,
            detail="AI model is busy",
        )

    start_time = perf_counter()

    try:

        with httpx.Client(
            timeout=httpx.Timeout(
                settings.OLLAMA_TIMEOUT,
                connect=5.0,
            ),
            trust_env=False,
        ) as client:

            with client.stream(
                "POST",
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json=payload,
            ) as response:

                response.raise_for_status()

                for line in response.iter_lines():

                    if not line.strip():
                        continue

                    data = json.loads(line)

                    if data.get("error"):

                        raise HTTPException(
                            status_code=502,
                            detail="AI generation failed",
                        )

                    token = data.get(
                        "message", {}
                    ).get("content", "")

                    if token:

                        yield {
                            "type": "token",
                            "content": token,
                        }

                    if data.get("done"):

                        prompt_tokens = data.get(
                            "prompt_eval_count", 0
                        )

                        completion_tokens = data.get(
                            "eval_count", 0
                        )

                        yield {
                            "type": "done",
                            "model": settings.OLLAMA_MODEL,
                            "prompt_tokens": prompt_tokens,
                            "completion_tokens": completion_tokens,
                            "total_tokens": (
                                prompt_tokens
                                + completion_tokens
                            ),
                            "generation_time_ms": round(
                                (perf_counter() - start_time)
                                * 1000,
                                2,
                            ),
                        }

                        return

                raise HTTPException(
                    status_code=502,
                    detail="AI stream ended unexpectedly",
                )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="AI generation timed out",
        )

    except httpx.ConnectError:

        raise HTTPException(
            status_code=503,
            detail="Ollama is unavailable",
        )

    except httpx.HTTPStatusError as exc:

        raise HTTPException(
            status_code=(
                503
                if exc.response.status_code == 404
                else 502
            ),
            detail="Local AI generation failed",
        )

    except (httpx.HTTPError, ValueError):

        logger.exception("AI streaming failed")

        raise HTTPException(
            status_code=502,
            detail="AI streaming failed",
        )

    finally:

        generation_slots.release()
