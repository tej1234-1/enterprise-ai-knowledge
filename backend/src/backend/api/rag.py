
from fastapi import APIRouter, Depends

from fastapi.responses import StreamingResponse

from sqlalchemy.orm import Session

from backend.db.session import get_db

from backend.models.user import User

from backend.core.dependencies import (
    get_current_user,
)

from backend.schemas.rag import (
    RAGRequest,
    RAGResponse,
)

from backend.services.rag_service import (
    generate_rag_answer,
)

from backend.services.streaming_service import (
    prepare_stream_context,
    stream_rag_answer,
)


router = APIRouter(
    prefix="/api/v1/rag",
    tags=["RAG - Document Intelligence"],
)


@router.post(
    "/ask",
    response_model=RAGResponse,
)
def ask_question(
    data: RAGRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return generate_rag_answer(
        data,
        current_user,
        db,
    )


@router.post("/stream")
def ask_question_stream(
    data: RAGRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    prepared = prepare_stream_context(
        data,
        current_user,
        db,
    )

    return StreamingResponse(
        stream_rag_answer(prepared),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-store",
            "X-Accel-Buffering": "no",
        },
    )
