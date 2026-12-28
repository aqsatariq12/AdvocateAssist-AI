import itertools
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from backend.api.deps import DB, Client
from backend.core.errors import ServiceUnavailable
from backend.schemas.case import CaseOut
from backend.schemas.chat import ChatCreateIn, ChatOut, MessageIn
from backend.schemas.common import MessageOut
from backend.services import chat_service, summary_service

router = APIRouter(prefix="/chats", tags=["AI legal assistant"])
log = logging.getLogger(__name__)
FAILED = "The assistant could not answer right now. Please check Ollama and your Gemini key, then try again."


@router.get("", response_model=list[ChatOut])
def list_chats(user: Client, db: DB, limit: int = 50):
    chats = chat_service.list_chats(db, user, min(max(limit, 1), 100))
    shared = chat_service.shared_chat_ids(db, user)
    for chat in chats:
        chat.can_delete = chat.id not in shared
    return chats


@router.delete("/{chat_id}", status_code=204)
def delete_chat(chat_id: str, user: Client, db: DB):
    chat_service.delete_chat(db, user, chat_id)

@router.post("", response_model=ChatOut, status_code=201)
def create_chat(data: ChatCreateIn, user: Client, db: DB):
    return chat_service.create_chat(db, user, data.first_message)


@router.get("/{chat_id}/messages", response_model=list[MessageOut])
def messages(chat_id: str, user: Client, db: DB):
    return chat_service.get_messages(db, user, chat_id)


@router.post("/{chat_id}/messages")
def send_message(chat_id: str, data: MessageIn, user: Client, db: DB):
    """Streams the assistant's answer as plain text."""
    chat = chat_service.get_chat(db, user, chat_id)     # ownership check
    pieces = chat_service.stream_reply(user.id, chat.agno_session_id, data.message)
    try:
        first = next(pieces, None)                      # fail with a proper status if the AI is down
    except Exception:
        log.exception("Chat failed")
        raise ServiceUnavailable(FAILED)
    if first is None:
        raise ServiceUnavailable(FAILED)
    return StreamingResponse(itertools.chain([first], pieces), media_type="text/plain; charset=utf-8")


@router.delete("/{chat_id}/if-empty", status_code=204)
def discard_if_empty(chat_id: str, user: Client, db: DB):
    chat = chat_service.get_chat(db, user, chat_id)
    chat_service.discard_if_empty(chat.id, user.id)


@router.get("/{chat_id}/case", response_model=CaseOut | None)
def latest_case(chat_id: str, user: Client, db: DB):
    case = summary_service.latest_for_chat(db, user, chat_id)
    return summary_service.to_case_out(case) if case else None


@router.post("/{chat_id}/summary", response_model=CaseOut, status_code=201)
def generate_summary(chat_id: str, user: Client, db: DB):
    return summary_service.to_case_out(summary_service.generate(db, user, chat_id))
