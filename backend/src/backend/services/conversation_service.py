
from datetime import datetime, timezone

from fastapi import HTTPException

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from backend.models.conversation import Conversation
from backend.models.message import Message
from backend.models.user import User


def get_conversation(
    conversation_id: int,
    current_user: User,
    db: Session,
    lock: bool = False,
):

    statement = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.organization_id
        == current_user.organization_id,
        Conversation.user_id == current_user.id,
    )

    if lock:
        statement = statement.with_for_update()

    conversation = db.scalar(statement)

    if conversation is None:

        raise HTTPException(
            status_code=404,
            detail="Conversation not found",
        )

    return conversation


def create_conversation(
    title: str,
    current_user: User,
    db: Session,
):

    conversation = Conversation(
        organization_id=current_user.organization_id,
        user_id=current_user.id,
        title=title.strip() or "New conversation",
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def list_conversations(
    current_user: User,
    db: Session,
    skip: int = 0,
    limit: int = 20,
):

    filters = (
        Conversation.organization_id
        == current_user.organization_id,
        Conversation.user_id == current_user.id,
    )

    conversations = db.scalars(
        select(Conversation)
        .where(*filters)
        .order_by(
            Conversation.updated_at.desc(),
            Conversation.id.desc(),
        )
        .offset(skip)
        .limit(limit)
    ).all()

    total = db.scalar(
        select(func.count(Conversation.id))
        .where(*filters)
    )

    return {
        "total": total,
        "conversations": conversations,
    }


def rename_conversation(
    conversation_id: int,
    title: str,
    current_user: User,
    db: Session,
):

    title = title.strip()

    if not title:

        raise HTTPException(
            status_code=422,
            detail="Title cannot be empty",
        )

    conversation = get_conversation(
        conversation_id,
        current_user,
        db,
        lock=True,
    )

    conversation.title = title

    conversation.updated_at = datetime.now(
        timezone.utc
    )

    db.commit()
    db.refresh(conversation)

    return conversation


def delete_conversation(
    conversation_id: int,
    current_user: User,
    db: Session,
):

    conversation = get_conversation(
        conversation_id,
        current_user,
        db,
        lock=True,
    )

    db.delete(conversation)
    db.commit()

    return {
        "message": "Conversation deleted successfully",
        "conversation_id": conversation_id,
    }


def list_messages(
    conversation_id: int,
    current_user: User,
    db: Session,
    skip: int = 0,
    limit: int = 100,
):

    get_conversation(
        conversation_id,
        current_user,
        db,
    )

    messages = db.scalars(
        select(Message)
        .where(
            Message.conversation_id == conversation_id
        )
        .order_by(Message.id.asc())
        .offset(skip)
        .limit(limit)
    ).all()

    total = db.scalar(
        select(func.count(Message.id))
        .where(
            Message.conversation_id == conversation_id
        )
    )

    return {
        "conversation_id": conversation_id,
        "total": total,
        "messages": messages,
    }


def save_chat_exchange(
    conversation_id: int,
    question: str,
    rag_result: dict,
    current_user: User,
    db: Session,
):

    conversation = get_conversation(
        conversation_id,
        current_user,
        db,
        lock=True,
    )

    try:

        user_message = Message(
            conversation_id=conversation_id,
            role="user",
            content=question,
            sources=[],
            response_metadata={},
        )

        db.add(user_message)
        db.flush()

        assistant_message = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=rag_result["answer"],
            sources=rag_result["sources"],
            response_metadata={
                key: value
                for key, value in rag_result.items()
                if key not in (
                    "question",
                    "answer",
                    "sources",
                )
            },
        )

        db.add(assistant_message)
        db.flush()

        if conversation.title == "New conversation":

            conversation.title = (
                " ".join(question.split())[:100]
            )

        conversation.updated_at = datetime.now(
            timezone.utc
        )

        user_message_id = user_message.id

        assistant_message_id = assistant_message.id

        db.commit()

    except Exception:

        db.rollback()
        raise

    return {
        **rag_result,
        "conversation_id": conversation_id,
        "user_message_id": user_message_id,
        "assistant_message_id": assistant_message_id,
    }
