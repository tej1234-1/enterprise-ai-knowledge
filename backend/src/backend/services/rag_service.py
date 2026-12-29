from backend.services.llm_service import LLM_MODEL

from time import perf_counter

from sqlalchemy.orm import Session

from backend.core.config import settings
from backend.models.user import User

from backend.schemas.rag import RAGRequest
from backend.schemas.search import SearchRequest

from backend.services.search_service import (
    semantic_search,
)

from backend.services.llm_service import (
    generate_answer,
)

from backend.services.prompt_service import (
    RAG_SYSTEM_PROMPT,
    build_context,
    build_rag_prompt,
)

from backend.services.citation_service import (
    validate_citations,
)


INSUFFICIENT_INFORMATION = (
    "I could not find sufficient information in "
    "the available documents to answer this question."
)


def generate_rag_answer(
    data: RAGRequest,
    current_user: User,
    db: Session,
):

    start_time = perf_counter()

    # Step 1: Create search request

    search_request = SearchRequest(
        query=data.question,
        top_k=data.top_k,
        min_similarity=data.min_similarity,
        document_id=data.document_id,
    )

    # Step 2: Retrieve relevant chunks

    search_response = semantic_search(
        search_request,
        current_user,
        db,
    )

    retrieval_time_ms = search_response[
        "search_time_ms"
    ]

    search_results = search_response["results"]

    retrieved_count = len(search_results)

    # Step 3: Build document context

    context, sources = build_context(
        search_results
    )

    context_count = len(sources)

    # Release database read transaction

    db.rollback()

    # Step 4: Handle missing context

    if not sources:

        return {
            "question": data.question,
            "answer": INSUFFICIENT_INFORMATION,
            "model": LLM_MODEL,
            "sources": [],
            "total_sources": 0,
            "retrieved_sources": retrieved_count,
            "context_sources": 0,
            "has_context": False,
            "citations_valid": False,
            "citation_count": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "retrieval_time_ms": retrieval_time_ms,
            "generation_time_ms": 0.0,
            "total_time_ms": round(
                (perf_counter() - start_time) * 1000,
                2,
            ),
        }

    # Step 5: Construct prompt

    prompt = build_rag_prompt(
        question=data.question,
        context=context,
    )

    # Step 6: Generate answer

    llm_response = generate_answer(
        prompt=prompt,
        system_prompt=RAG_SYSTEM_PROMPT,
    )

    # Step 7: Validate citations

    citation_result = validate_citations(
        answer=llm_response["answer"],
        sources=sources,
    )

    citations_valid = citation_result[
        "is_valid"
    ]

    if citations_valid:

        answer = citation_result["answer"]

        cited_sources = citation_result[
            "cited_sources"
        ]

    else:

        answer = INSUFFICIENT_INFORMATION

        cited_sources = []

    # Step 8: Return validated response

    return {
        "question": data.question,
        "answer": answer,
        "model": llm_response["model"],

        "sources": cited_sources,

        "total_sources": len(cited_sources),

        "retrieved_sources": retrieved_count,

        "context_sources": context_count,

        "has_context": True,

        "citations_valid": citations_valid,

        "citation_count": len(cited_sources),

        "prompt_tokens": llm_response[
            "prompt_tokens"
        ],

        "completion_tokens": llm_response[
            "completion_tokens"
        ],

        "total_tokens": llm_response[
            "total_tokens"
        ],

        "retrieval_time_ms": retrieval_time_ms,

        "generation_time_ms": llm_response[
            "generation_time_ms"
        ],

        "total_time_ms": round(
            (perf_counter() - start_time) * 1000,
            2,
        ),
    }
