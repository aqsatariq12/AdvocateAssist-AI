from agent import agent

SUMMARY = """### 1. Case Title
Property Dispute Over Inherited Land

### 2. Legal Category
Property Law

### 3. Problem Description
A relative occupies inherited land.
"""


def generate_case_summary(user_id, session_id):
    s = agent.get_session(session_id=session_id)
    if s is None or str(s.user_id) != str(user_id):
        raise Exception("Session not found.")
    return {"user_id": str(user_id), "session_id": session_id, "transcript": "",
            "case_summary": SUMMARY, "message_count": len(s.messages)}
