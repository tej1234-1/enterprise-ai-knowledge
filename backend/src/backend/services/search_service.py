
import logging

from time import perf_counter

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.document import Document
from backend.models.document_chunk import DocumentChunk
from backend.models.user import User

from backend.schemas.search import SearchRequest

from backend.services.embedding_service import (
    generate_query_embedding,
    EMBEDDING_MODEL,
)


from backend.services.quota_service import (
    reserve_embedding_quota,
)


logger = logging.getLogger(__name__)


def semantic_search(
    data: SearchRequest,
    current_user: User,
    db: Session,
):

    start_time = perf_counter()

    organization_id = current_user.organization_id

    # Validate optional document filter

    if data.document_id is not None:

        document = db.scalar(
            select(Document).where(
                Document.id == data.document_id,
                Document.organization_id
                == organization_id,
            )
        )

        if document is None:

            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

    # Generate query embedding using active provider

    try:

        reserve_embedding_quota(
            user_id=current_user.id,
            organization_id=current_user.organization_id,
            units=1,
        )

        query_embedding = generate_query_embedding(
            data.query
        )

    except HTTPException:

        raise

    except Exception:

        logger.exception(
            "Search query embedding generation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to generate query embedding",
        ) from None

    # Calculate cosine distance

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    similarity = (1 - distance).label(
        "similarity_score"
    )

    # Construct tenant-isolated search query

    statement = (
        select(
            DocumentChunk.id.label("chunk_id"),
            DocumentChunk.document_id,
            Document.filename,
            DocumentChunk.chunk_index,
            DocumentChunk.page_number,
            DocumentChunk.content,
            similarity,
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id,
        )
        .where(
            DocumentChunk.organization_id
            == organization_id,

            Document.organization_id
            == organization_id,

            Document.status == "completed",

            DocumentChunk.embedding.is_not(None),

            DocumentChunk.embedding_model
            == EMBEDDING_MODEL,

            distance <= 1 - data.min_similarity,
        )
    )

    # Apply document-specific filter

    if data.document_id is not None:

        statement = statement.where(
            DocumentChunk.document_id
            == data.document_id
        )

    # Rank results by cosine distance

    statement = (
        statement
        .order_by(distance.asc())
        .limit(data.top_k)
    )

    rows = db.execute(
        statement
    ).mappings().all()

    results = []

    for row in rows:

        results.append({
            "chunk_id": row["chunk_id"],
            "document_id": row["document_id"],
            "filename": row["filename"],
            "chunk_index": row["chunk_index"],
            "page_number": row["page_number"],
            "content": row["content"],
            "similarity_score": round(
                float(row["similarity_score"]),
                4,
            ),
        })

    search_time_ms = round(
        (perf_counter() - start_time) * 1000,
        2,
    )

    return {
        "query": data.query,
        "total_results": len(results),
        "search_time_ms": search_time_ms,
        "embedding_model": EMBEDDING_MODEL,
        "results": results,
    }
