"""Test stand-in for scripts/agent.py (no Gemini / Ollama / PostgreSQL needed)."""
from types import SimpleNamespace as NS

DB_URL = "unused"
SESSIONS = {}


class FakeAgent:
    model = NS(id="fake-model")

    def deep_copy(self):
        return self

    def run(self, text, stream=False, user_id=None, session_id=None):
        s = SESSIONS.setdefault(session_id, NS(user_id=user_id, messages=[]))
        if s.user_id != user_id:
            raise PermissionError("wrong user")
        s.messages.append(NS(role="user", content=text))
        # what Agno really stores: an assistant message that ONLY holds a tool call
        s.messages.append(NS(role="assistant", content=None, tool_calls=[{"name": "search_knowledge_base"}]))
        reply = "Under Pakistani law you can file a complaint."
        s.messages.append(NS(role="assistant", content=reply))
        yield NS(event="ToolCallStarted", content=None)
        for part in ("Under Pakistani law ", "you can file ", "a complaint."):
            yield NS(event="RunContent", content=part)

    def get_session(self, session_id=None, user_id=None):
        s = SESSIONS.get(session_id)
        if s is None or (user_id is not None and s.user_id != user_id):
            return None
        return s

    def get_chat_history(self, session_id=None):
        return list(SESSIONS[session_id].messages)


agent = FakeAgent()
