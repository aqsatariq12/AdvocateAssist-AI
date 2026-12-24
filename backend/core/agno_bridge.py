"""The ONLY place that touches your existing scripts/ (Agno agents, summary agent, e-mail).

We import them as they are. We never edit scripts/*.py.
"""
import sys
from functools import lru_cache

from dotenv import load_dotenv

from backend.core.config import ROOT, get_settings


def _prepare():
    scripts = str(get_settings().scripts_dir)
    if scripts not in sys.path:
        sys.path.append(scripts)  # your scripts use imports like "from agent import agent"
    load_dotenv(ROOT / ".env")


@lru_cache
def agent_module():
    _prepare()
    import agent  # scripts/agent.py
    return agent


@lru_cache
def case_module():
    _prepare()
    import case_summary_agent  # scripts/case_summary_agent.py
    return case_summary_agent


@lru_cache
def email_module():
    _prepare()
    import email_service  # scripts/email_service.py
    return email_service


def chat_agent():
    """A private copy of the legal assistant for ONE request (the agent logic is unchanged).

    deep_copy() shares the database and knowledge base but not per-request state,
    so two users can never interfere with each other.
    """
    return agent_module().agent.deep_copy()
