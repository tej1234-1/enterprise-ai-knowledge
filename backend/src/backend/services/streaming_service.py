from backend.services.llm_service import LLM_MODEL

import logging

from contextlib import closing
from time import perf_counter

from fastapi import HTTPException
from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.core.sse import create_sse_event

from backend.models.user import User

from backend.schemas.rag import RAGRequest
from backend.schemas.search import SearchRequest

from backend.services.search_service import (
    semantic_search,
)

from backend.services.prompt_service import (
    RAG_SYSTEM_PROMPT,
    build_context,
    build_rag_prompt,
)

from backend.services.llm_service import (
    stream_answer,
)

from backend.services.citation_service import (
    validate_citations,
)

from backend.services.rag_service import (
    INSUFFICIENT_INFORMATION,
)


logger = logging.getLogger(__name__)


def prepare_stream_context(
    data: RAGRequest,
    current_user: User,
    db: Session,
):

    search_request = SearchRequest(
        query=data.question,
        top_k=data.top_k,
        min_similarity=data.min_similarity,
        document_id=data.document_id,
    )

    search_response = semantic_search(
        search_request,
        current_user,
        db,
    )

    context, sources = build_context(
        search_response["results"]
    )

    prepared = {
        "question": data.question,
        "context": context,
        "sources": sources,
        "retrieved_sources": len(
            search_response["results"]
        ),
        "retrieval_time_ms": search_response[
            "search_time_ms"
        ],
    }

    db.rollback()

    return prepared


def stream_rag_answer(prepared: dict):

    start_time = perf_counter()

    question = prepared["question"]
    context = prepared["context"]
    sources = prepared["sources"]

    retrieval_time_ms = prepared[
        "retrieval_time_ms"
    ]

    retrieved_count = prepared[
        "retrieved_sources"
    ]

    result = {
        "question": question,
        "answer": INSUFFICIENT_INFORMATION,
        "model": LLM_MODEL,
        "sources": [],
        "total_sources": 0,
        "retrieved_sources": retrieved_count,
        "context_sources": len(sources),
        "has_context": bool(sources),
        "citations_valid": False,
        "citation_count": 0,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "retrieval_time_ms": retrieval_time_ms,
        "generation_time_ms": 0.0,
        "total_time_ms": 0.0,
    }

    try:

        yield create_sse_event(
            "status",
            {
                "message": "Document retrieval completed",
                "retrieved_sources": retrieved_count,
                "context_sources": len(sources),
            },
        )

        if not sources:

            result["total_time_ms"] = round(
                retrieval_time_ms
                + (perf_counter() - start_time) * 1000,
                2,
            )

            yield create_sse_event(
                "done",
                result,
            )

            return

        prompt = build_rag_prompt(
            question=question,
            context=context,
        )

        yield create_sse_event(
            "status",
            {
                "message": "Generating answer",
            },
        )

        answer_parts = []

        generation_finished = False

        with closing(
            stream_answer(
                prompt=prompt,
                system_prompt=RAG_SYSTEM_PROMPT,
            )
        ) as events:

            for event in events:

                if event["type"] == "token":

                    content = event["content"]

                    answer_parts.append(content)

                    yield create_sse_event(
                        "token",
                        {
                            "content": content,
                            "provisional": True,
                        },
                    )

                elif event["type"] == "done":

                    generation_finished = True

                    for key in (
                        "model",
                        "prompt_tokens",
                        "completion_tokens",
                        "total_tokens",
                        "generation_time_ms",
                    ):

                        result[key] = event[key]

        if not generation_finished:

            raise HTTPException(
                status_code=502,
                detail="Incomplete AI response",
            )

        complete_answer = "".join(
            answer_parts
        )

        yield create_sse_event(
            "status",
            {
                "message": "Validating citations",
            },
        )

        citation_result = validate_citations(
            answer=complete_answer,
            sources=sources,
        )

        if citation_result["is_valid"]:

            cited_sources = citation_result[
                "cited_sources"
            ]

            result.update({
                "answer": citation_result["answer"],
                "sources": cited_sources,
                "total_sources": len(cited_sources),
                "citations_valid": True,
                "citation_count": len(cited_sources),
            })

        result["total_time_ms"] = round(
            retrieval_time_ms
            + (perf_counter() - start_time) * 1000,
            2,
        )

        yield create_sse_event(
            "done",
            result,
        )

    except HTTPException as exc:

        yield create_sse_event(
            "error",
            {
                "status_code": exc.status_code,
                "message": exc.detail,
            },
        )

    except Exception:

        logger.exception(
            "RAG streaming failed"
        )

        yield create_sse_event(
            "error",
            {
                "status_code": 500,
                "message": "Unable to generate response",
            },
        )
