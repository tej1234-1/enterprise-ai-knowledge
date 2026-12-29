
import logging

from datetime import datetime, timezone
from threading import Lock

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.core.config import APP_ENV, settings

from backend.models.document import Document
from backend.models.document_chunk import DocumentChunk
from backend.models.user import User

from backend.services.cloud_embedding_service import (
    generate_cloud_embeddings,
)


from backend.services.quota_service import (
    reserve_embedding_quota,
    CLOUD_MAX_CHUNKS_PER_DOCUMENT,
)


logger = logging.getLogger(__name__)


LOCAL_EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

EMBEDDING_DIMENSIONS = 384

EMBEDDING_MODEL = (
    f"google/{settings.GEMINI_EMBEDDING_MODEL}"
    if APP_ENV == "cloud"
    else LOCAL_EMBEDDING_MODEL
)

BATCH_SIZE = 32

_model = None
_model_lock = Lock()
_inference_lock = Lock()


def get_embedding_model():

    global _model

    with _model_lock:

        if _model is None:

            # Import only when local mode needs it.
            from sentence_transformers import (
                SentenceTransformer,
            )

            logger.info(
                "Loading local embedding model"
            )

            _model = SentenceTransformer(
                LOCAL_EMBEDDING_MODEL,
                device="cpu",
            )

            logger.info(
                "Embedding model loaded successfully"
            )

    return _model


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:

    if not texts:
        return []

    if any(not text.strip() for text in texts):
        raise ValueError(
            "Empty text cannot be embedded"
        )

    if APP_ENV == "cloud":

        if (
            settings.GEMINI_EMBEDDING_DIMENSIONS
            != EMBEDDING_DIMENSIONS
        ):
            raise HTTPException(
                status_code=503,
                detail="Embedding dimension configuration mismatch",
            )

        return generate_cloud_embeddings(
            texts,
            task_type="RETRIEVAL_DOCUMENT",
        )

    model = get_embedding_model()

    with _inference_lock:

        embeddings = model.encode(
            texts,
            batch_size=BATCH_SIZE,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )

    if embeddings.shape != (
        len(texts),
        EMBEDDING_DIMENSIONS,
    ):
        raise ValueError(
            "Unexpected embedding dimensions"
        )

    return embeddings.tolist()


def generate_query_embedding(
    query: str,
) -> list[float]:

    if APP_ENV == "cloud":

        if (
            settings.GEMINI_EMBEDDING_DIMENSIONS
            != EMBEDDING_DIMENSIONS
        ):
            raise HTTPException(
                status_code=503,
                detail="Embedding dimension configuration mismatch",
            )

        return generate_cloud_embeddings(
            [query],
            task_type="RETRIEVAL_QUERY",
        )[0]

    return generate_embeddings([query])[0]


def generate_document_embeddings(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = db.scalar(
        select(Document)
        .where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id,
        )
        .with_for_update()
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    if document.status != "completed":

        raise HTTPException(
            status_code=409,
            detail="Document must be processed first",
        )

    chunks = db.scalars(
        select(DocumentChunk)
        .where(
            DocumentChunk.document_id == document_id,
            DocumentChunk.organization_id
            == current_user.organization_id,
        )
        .order_by(DocumentChunk.chunk_index)
    ).all()

    if not chunks:

        raise HTTPException(
            status_code=409,
            detail="Document must be chunked first",
        )

    if (
        APP_ENV == "cloud"
        and len(chunks) > CLOUD_MAX_CHUNKS_PER_DOCUMENT
    ):
        db.rollback()

        raise HTTPException(
            status_code=422,
            detail="Document exceeds the cloud chunk limit",
        )

    pending_chunks = [
        chunk
        for chunk in chunks
        if chunk.embedding is None
        or chunk.embedding_model != EMBEDDING_MODEL
    ]

    skipped_chunks = (
        len(chunks) - len(pending_chunks)
    )

    try:

        for start in range(
            0,
            len(pending_chunks),
            BATCH_SIZE,
        ):

            batch = pending_chunks[
                start:start + BATCH_SIZE
            ]

            texts = [
                chunk.content
                for chunk in batch
            ]

            reserve_embedding_quota(
                user_id=current_user.id,
                organization_id=current_user.organization_id,
                units=len(texts),
            )

            embeddings = generate_embeddings(
                texts
            )

            timestamp = datetime.now(
                timezone.utc
            )

            for chunk, embedding in zip(
                batch,
                embeddings,
                strict=True,
            ):

                chunk.embedding = embedding

                chunk.embedding_model = (
                    EMBEDDING_MODEL
                )

                chunk.embedded_at = timestamp

        db.commit()

    except HTTPException:

        db.rollback()
        raise

    except Exception:

        db.rollback()

        logger.exception(
            "Embedding generation failed for document %s",
            document_id,
        )

        raise HTTPException(
            status_code=500,
            detail="Embedding generation failed",
        ) from None

    return {
        "message": (
            "Document embeddings generated successfully"
        ),
        "document_id": document_id,
        "total_chunks": len(chunks),
        "generated_embeddings": len(pending_chunks),
        "skipped_chunks": skipped_chunks,
        "model": EMBEDDING_MODEL,
        "dimensions": EMBEDDING_DIMENSIONS,
    }


def get_embedding_status(
    document_id: int,
    current_user: User,
    db: Session,
):

    document = db.scalar(
        select(Document).where(
            Document.id == document_id,
            Document.organization_id
            == current_user.organization_id,
        )
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    total_chunks = db.scalar(
        select(func.count(DocumentChunk.id))
        .where(
            DocumentChunk.document_id == document_id,
            DocumentChunk.organization_id
            == current_user.organization_id,
        )
    )

    embedded_chunks = db.scalar(
        select(func.count(DocumentChunk.id))
        .where(
            DocumentChunk.document_id == document_id,
            DocumentChunk.organization_id
            == current_user.organization_id,
            DocumentChunk.embedding.is_not(None),
            DocumentChunk.embedding_model
            == EMBEDDING_MODEL,
        )
    )

    pending_chunks = (
        total_chunks - embedded_chunks
    )

    progress = (
        round(
            embedded_chunks / total_chunks * 100,
            2,
        )
        if total_chunks > 0
        else 0.0
    )

    return {
        "document_id": document_id,
        "total_chunks": total_chunks,
        "embedded_chunks": embedded_chunks,
        "pending_chunks": pending_chunks,
        "progress_percentage": progress,
        "is_ready": (
            document.status == "completed"
            and total_chunks > 0
            and pending_chunks == 0
        ),
    }
