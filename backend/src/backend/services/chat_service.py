
import json
import logging

from contextlib import closing

from fastapi import HTTPException

from sqlalchemy.orm import Session

from backend.core.sse import create_sse_event
from backend.db.session import SessionLocal

from backend.models.user import User

from backend.schemas.conversation import (
    ConversationChatRequest,
)

from backend.services.conversation_service import (
    get_conversation,
    save_chat_exchange,
)

from backend.services.rag_service import (
    generate_rag_answer,
)

from backend.services.streaming_service import (
    prepare_stream_context,
    stream_rag_answer,
)


logger = logging.getLogger(__name__)


def chat_with_conversation(
    conversation_id: int,
    data: ConversationChatRequest,
    current_user: User,
    db: Session,
):

    get_conversation(
        conversation_id,
        current_user,
        db,
    )

    result = generate_rag_answer(
        data,
        current_user,
        db,
    )

    return save_chat_exchange(
        conversation_id=conversation_id,
        question=data.question,
        rag_result=result,
        current_user=current_user,
        db=db,
    )


def prepare_conversation_stream(
    conversation_id: int,
    data: ConversationChatRequest,
    current_user: User,
    db: Session,
):

    get_conversation(
        conversation_id,
        current_user,
        db,
    )

    user_id = current_user.id

    prepared = prepare_stream_context(
        data,
        current_user,
        db,
    )

    return {
        "conversation_id": conversation_id,
        "user_id": user_id,
        "question": data.question,
        "prepared": prepared,
    }


def stream_conversation_chat(
    chat_context: dict,
):

    conversation_id = chat_context[
        "conversation_id"
    ]

    try:

        with closing(
            stream_rag_answer(
                chat_context["prepared"]
            )
        ) as events:

            for event in events:

                if event.startswith("event: done\n"):

                    data_line = next(
                        line
                        for line in event.splitlines()
                        if line.startswith("data: ")
                    )

                    result = json.loads(
                        data_line[6:]
                    )

                    with SessionLocal() as db:

                        user = db.get(
                            User,
                            chat_context["user_id"],
                        )

                        if user is None or not user.is_active:

                            raise HTTPException(
                                status_code=401,
                                detail="User is unavailable",
                            )

                        saved_result = save_chat_exchange(
                            conversation_id=conversation_id,
                            question=chat_context["question"],
                            rag_result=result,
                            current_user=user,
                            db=db,
                        )

                    yield create_sse_event(
                        "done",
                        saved_result,
                    )

                    return

                yield event

                if event.startswith("event: error\n"):
                    return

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
            "Conversation streaming failed"
        )

        yield create_sse_event(
            "error",
            {
                "status_code": 500,
                "message": "Unable to save conversation",
            },
        )
