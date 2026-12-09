
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend.schemas.rag import RAGRequest, RAGResponse


class ConversationCreate(BaseModel):

    title: str = Field(
        default="New conversation",
        min_length=1,
        max_length=150,
    )


class ConversationUpdate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=150,
    )


class ConversationResponse(BaseModel):

    id: int
    organization_id: int
    user_id: int
    title: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class ConversationListResponse(BaseModel):

    total: int
    conversations: list[ConversationResponse]


class MessageResponse(BaseModel):

    id: int
    conversation_id: int

    role: Literal["user", "assistant"]

    content: str
    sources: list[dict]
    response_metadata: dict
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )


class MessageListResponse(BaseModel):

    conversation_id: int
    total: int
    messages: list[MessageResponse]


class ConversationChatRequest(RAGRequest):

    pass


class ConversationChatResponse(RAGResponse):

    conversation_id: int
    user_message_id: int
    assistant_message_id: int
