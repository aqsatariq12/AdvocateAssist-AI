"""Clean conversation transcripts: ONLY what the client and the assistant said.

Agno's get_chat_history() drops system and tool-RESULT messages, but it still returns the
assistant messages that only contain tool calls (for example "search_knowledge_base").
Those messages have no text, so we keep only user/assistant messages that have real text.
"""
import logging

from backend.core import agno_bridge
from backend.core.errors import NotFound

log = logging.getLogger(__name__)


def clean_messages(agno_session_id: str, owner_user_id: int) -> list[dict]:
    """[{'role': 'user'|'assistant', 'content': str}] - verified to belong to owner_user_id."""
    agent = agno_bridge.agent_module().agent
    try:
        session = agent.get_session(session_id=agno_session_id, user_id=str(owner_user_id))
        if session is None:
            raise NotFound("Conversation not found.")
        history = agent.get_chat_history(session_id=agno_session_id)
    except NotFound:
        raise
    except Exception:
        log.exception("Could not read the conversation from Agno")
        raise NotFound("The conversation could not be loaded.")

    messages = []
    for m in history:
        content = (str(m.content).strip() if m.content is not None else "")
        if m.role in ("user", "assistant") and content:
            messages.append({"role": m.role, "content": content})
    return messages


def to_text(messages: list[dict]) -> str:
    """Same text layout your email_service.create_transcript_pdf() already understands."""
    lines = []
    for index, m in enumerate(messages, start=1):
        lines.append(f"\nMessage {index} - {m['role'].upper()}")
        lines.append(m["content"])
    return "\n".join(lines)
