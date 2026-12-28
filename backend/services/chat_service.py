"""Conversations: one chat_sessions row + one Agno session per conversation.

* The row and the Agno session are created when the FIRST message is sent.
* chat_sessions.id and agno_session_id hold the same UUID.
* Every function checks that the conversation belongs to the logged-in user.
"""
import logging
import uuid

from sqlalchemy import delete, exists, select
from sqlalchemy.orm import Session

from backend.core import agno_bridge
from backend.core.database import SessionLocal
from backend.core.errors import Conflict, NotFound
from backend.models import CaseReferral, ChatSession, User
from backend.services import transcript

log = logging.getLogger(__name__)
TITLE_MAX = 60


def make_title(first_message: str) -> str:
    title = " ".join((first_message or "").split())
    if not title:
        return "New conversation"
    return title if len(title) <= TITLE_MAX else title[: TITLE_MAX - 1].rstrip() + "…"


def list_chats(db: Session, user: User, limit: int = 50) -> list[ChatSession]:
    stmt = (select(ChatSession)
            .where(ChatSession.user_id == user.id, ChatSession.agno_session_id.is_not(None),
                   ChatSession.agno_session_id != "")
            .order_by(ChatSession.created_at.desc()).limit(limit))
    return list(db.scalars(stmt))


def get_chat(db: Session, user: User, chat_id: str) -> ChatSession:
    try:
        chat_id = str(uuid.UUID(str(chat_id)))
    except (ValueError, AttributeError, TypeError):
        raise NotFound("Conversation not found.")
    chat = db.scalars(select(ChatSession).where(
        ChatSession.id == chat_id, ChatSession.user_id == user.id)).first()
    if chat is None or not chat.agno_session_id:
        raise NotFound("Conversation not found.")
    return chat


def create_chat(db: Session, user: User, first_message: str) -> ChatSession:
    new_id = str(uuid.uuid4())
    chat = ChatSession(id=new_id, user_id=user.id, title=make_title(first_message),
                       agno_session_id=new_id)
    db.add(chat)
    db.commit()
    db.refresh(chat)
    return chat


def get_messages(db: Session, user: User, chat_id: str) -> list[dict]:
    chat = get_chat(db, user, chat_id)
    try:
        return transcript.clean_messages(chat.agno_session_id, user.id)
    except NotFound:
        return []   # chat row exists but no message has been stored yet


def stream_reply(user_id: int, agno_session_id: str, user_text: str):
    """Yield pieces of the assistant's answer. Uses your Agno agent unchanged."""
    agent = agno_bridge.chat_agent()
    for event in agent.run(user_text, stream=True, user_id=str(user_id), session_id=agno_session_id):
        name = getattr(event, "event", "")
        name = getattr(name, "value", name)
        if name and name != "RunContent":
            continue
        piece = getattr(event, "content", None)
        if isinstance(piece, str) and piece:
            yield piece


def discard_if_empty(chat_id: str, user_id: int) -> None:
    """If the very first message failed (no Agno session exists), remove the empty row."""
    try:
        session = agno_bridge.agent_module().agent.get_session(
            session_id=chat_id, user_id=str(user_id))
    except Exception:
        session = "unknown"
    if session is not None:
        return
    with SessionLocal() as db:
        has_case = exists().where(CaseReferral.chat_session_id == ChatSession.id)
        db.execute(delete(ChatSession).where(
            ChatSession.id == chat_id, ChatSession.user_id == user_id, ~has_case))
        db.commit()

SENT = ("matched", "completed")


def shared_chat_ids(db: Session, user: User) -> set[str]:
    return set(db.scalars(select(CaseReferral.chat_session_id).where(
        CaseReferral.user_id == user.id, CaseReferral.referral_status.in_(SENT))))


def delete_chat(db: Session, user: User, chat_id: str) -> None:
    chat = get_chat(db, user, chat_id)          # must belong to this user
    session_id = chat.agno_session_id

    cases = db.scalars(select(CaseReferral).where(
        CaseReferral.chat_session_id == chat.id).with_for_update()).all()
    if any(c.referral_status in SENT for c in cases):
        raise Conflict("This conversation was sent to an advocate, so it cannot be deleted.")

    # unsent summaries belong to this chat, so they go first
    db.execute(delete(CaseReferral).where(CaseReferral.chat_session_id == chat.id))
    db.execute(delete(ChatSession).where(ChatSession.id == chat.id))
    db.commit()

    try:
        agno_bridge.agent_module().agent.delete_session(session_id=session_id, user_id=str(user.id))
    except Exception:
        log.exception("Could not delete the Agno session")