
from contextlib import closing
from threading import BoundedSemaphore

from fastapi import HTTPException

from backend.core.config import APP_ENV, settings

from backend.services.local_llm_service import (
    get_llm_health as get_local_llm_health,
    generate_answer as generate_local_answer,
    stream_answer as stream_local_answer,
)

from backend.services.cloud_llm_service import (
    get_cloud_llm_health,
    generate_cloud_answer,
    stream_cloud_answer,
)


DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful enterprise AI assistant. "
    "Provide clear, accurate and concise answers. "
    "If you do not know something, say so. "
    "Do not invent information."
)


LLM_PROVIDER = (
    "groq"
    if APP_ENV == "cloud"
    else "ollama"
)


LLM_MODEL = (
    settings.GROQ_MODEL
    if APP_ENV == "cloud"
    else settings.OLLAMA_MODEL
)


cloud_generation_slots = BoundedSemaphore(1)


def get_llm_health():

    if APP_ENV == "cloud":

        return get_cloud_llm_health()

    return get_local_llm_health()


def generate_answer(
    prompt: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
):

    if not prompt.strip():

        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty",
        )

    if APP_ENV == "local":

        return generate_local_answer(
            prompt=prompt,
            system_prompt=system_prompt,
        )

    if not cloud_generation_slots.acquire(
        blocking=False
    ):

        raise HTTPException(
            status_code=429,
            detail="Cloud AI is busy. Please try again.",
        )

    try:

        return generate_cloud_answer(
            prompt=prompt,
            system_prompt=system_prompt,
        )

    finally:

        cloud_generation_slots.release()


def stream_answer(
    prompt: str,
    system_prompt: str = DEFAULT_SYSTEM_PROMPT,
):

    if not prompt.strip():

        raise HTTPException(
            status_code=400,
            detail="Prompt cannot be empty",
        )

    if APP_ENV == "local":

        with closing(
            stream_local_answer(
                prompt=prompt,
                system_prompt=system_prompt,
            )
        ) as events:

            yield from events

        return

    if not cloud_generation_slots.acquire(
        blocking=False
    ):

        raise HTTPException(
            status_code=429,
            detail="Cloud AI is busy. Please try again.",
        )

    try:

        with closing(
            stream_cloud_answer(
                prompt=prompt,
                system_prompt=system_prompt,
            )
        ) as events:

            yield from events

    finally:

        cloud_generation_slots.release()
