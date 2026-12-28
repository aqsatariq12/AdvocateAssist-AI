"""Integration tests. They run against a THROW-AWAY PostgreSQL database:

    set TEST_DB_URL=postgresql+psycopg://user:pass@localhost:5432/advocateassist_test
    pytest -q

The AI agents, the e-mail sender and the matching model are replaced by fakes in
tests/fake_scripts, so no Gemini / Ollama / SMTP is used. The tables are DROPPED and
re-created before the run - never point TEST_DB_URL at your real database.
"""
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEST_DB_URL = os.environ.get("TEST_DB_URL")
if not TEST_DB_URL:
    pytest.exit("Set TEST_DB_URL to a throw-away database (its tables will be dropped).", 2)
if "advocateassist_test" not in TEST_DB_URL and "test" not in TEST_DB_URL.rsplit("/", 1)[-1]:
    pytest.exit("TEST_DB_URL must point to a database whose name contains 'test'.", 2)

os.environ["DB_URL"] = TEST_DB_URL
os.environ["SCRIPTS_DIR"] = str(ROOT / "tests" / "fake_scripts")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "frontend"))

from backend.agents import matching_agent  # noqa: E402
from backend.core import agno_bridge, security, throttle  # noqa: E402
from backend.core.database import SessionLocal, engine  # noqa: E402
from backend.models import Base, LawyerProfile, User  # noqa: E402


def _fake_choose(case_text, options):
    for name in options:
        if name.split()[0].lower() in case_text.lower():
            return name, "Matches the legal category of the case."
    return None, "No listed specialization fits."


@pytest.fixture(scope="session", autouse=True)
def _database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield


@pytest.fixture(autouse=True)
def _fakes(monkeypatch):
    monkeypatch.setattr(matching_agent, "choose", _fake_choose)
    throttle._state.clear()
    mail = agno_bridge.email_module()
    mail.SENT.clear()
    mail.FAIL["on"] = False
    yield


@pytest.fixture
def mail():
    return agno_bridge.email_module()


def make_user(role, email, password="Password123", name="Test User", **profile):
    with SessionLocal() as db:
        approved = profile.get("approved", False)
        user = User(username=email.split("@")[0], email=email, role=role,
                    password_hash=security.hash_password(password),
                    is_active=True, is_verified=(role != "lawyer" or approved))
        db.add(user)
        db.flush()
        if role == "lawyer":
            db.add(LawyerProfile(user_id=user.id, full_name=name, bar_council="Lahore Bar",
                                 license_number=profile.get("license", f"L-{email}"),
                                 specialization=profile.get("specialization", "Property Law"),
                                 experience_years=5,
                                 verification_status="approved" if approved else "pending"))
        db.commit()
        return user.id
