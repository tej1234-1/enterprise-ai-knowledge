
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from backend.db.session import get_db
from backend.models.user import User

from backend.core.dependencies import get_current_user

from backend.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationListResponse,
    MessageListResponse,
    ConversationChatRequest,
    ConversationChatResponse,
)

from backend.services.conversation_service import (
    create_conversation,
    list_conversations,
    get_conversation,
    rename_conversation,
    delete_conversation,
    list_messages,
)

from backend.services.chat_service import (
    chat_with_conversation,
    prepare_conversation_stream,
    stream_conversation_chat,
)

from backend.services.quota_service import (
    reserve_ai_quota,
)


router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"],
)


@router.post(
    "",
    status_code=201,
    response_model=ConversationResponse,
)
def create(
    data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return create_conversation(
        data.title,
        current_user,
        db,
    )


@router.get(
    "",
    response_model=ConversationListResponse,
)
def list_all(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return list_conversations(
        current_user,
        db,
        skip,
        limit,
    )


@router.get(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
def retrieve(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return get_conversation(
        conversation_id,
        current_user,
        db,
    )


@router.patch(
    "/{conversation_id}",
    response_model=ConversationResponse,
)
def rename(
    conversation_id: int,
    data: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return rename_conversation(
        conversation_id,
        data.title,
        current_user,
        db,
    )


@router.delete("/{conversation_id}")
def delete(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return delete_conversation(
        conversation_id,
        current_user,
        db,
    )


@router.get(
    "/{conversation_id}/messages",
    response_model=MessageListResponse,
)
def messages(
    conversation_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return list_messages(
        conversation_id,
        current_user,
        db,
        skip,
        limit,
    )


@router.post(
    "/{conversation_id}/chat",
    response_model=ConversationChatResponse,
)
def chat(
    conversation_id: int,
    data: ConversationChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    get_conversation(
        conversation_id,
        current_user,
        db,
    )

    reserve_ai_quota(
        user_id=current_user.id,
        organization_id=current_user.organization_id,
    )

    return chat_with_conversation(
        conversation_id,
        data,
        current_user,
        db,
    )


@router.post("/{conversation_id}/stream")
def stream(
    conversation_id: int,
    data: ConversationChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    get_conversation(
        conversation_id,
        current_user,
        db,
    )

    reserve_ai_quota(
        user_id=current_user.id,
        organization_id=current_user.organization_id,
    )

    prepared = prepare_conversation_stream(
        conversation_id,
        data,
        current_user,
        db,
    )

    return StreamingResponse(
        stream_conversation_chat(prepared),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-store",
            "X-Accel-Buffering": "no",
        },
    )
