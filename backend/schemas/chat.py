from datetime import datetime

from pydantic import BaseModel, Field

from backend.schemas.common import ORMModel


class ChatOut(ORMModel):
    id: str
    title: str | None
    created_at: datetime
    can_delete: bool = True


class ChatStreamIn(BaseModel):
    chat_id: str | None = None   # None = start a new conversation
    message: str = Field(min_length=1, max_length=4000)


class ChatCreateIn(BaseModel):
    first_message: str = Field(min_length=1, max_length=4000)


class MessageIn(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
