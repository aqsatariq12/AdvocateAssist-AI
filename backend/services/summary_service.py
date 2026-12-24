"""Case summaries (uses your case_summary_agent.generate_case_summary as it is)."""
import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core import agno_bridge
from backend.core.errors import BadRequest, NotFound, ServiceUnavailable
from backend.core.summary_parser import SECTION_NAMES, parse_summary  # noqa: F401
from backend.models import CaseReferral, ChatSession, User
from backend.schemas.case import CaseListItem, CaseOut
from backend.services import chat_service, transcript

log = logging.getLogger(__name__)

def _first_line(value: str, limit: int) -> str:
    for line in (value or "").splitlines():
        clean = line.strip().lstrip("#*-• ").replace("**", "").strip()
        if clean:
            return clean[:limit]
    return ""


def title_from(markdown: str) -> str:
    return _first_line(parse_summary(markdown).get("Case Title", ""), 200) or "Untitled case"


def category_from(markdown: str) -> str:
    return _first_line(parse_summary(markdown).get("Legal Category", ""), 150)


def title_of(case: CaseReferral) -> str:
    return case.case_title or title_from(case.case_summary)


def to_list_item(case: CaseReferral) -> CaseListItem:
    return CaseListItem(
        id=case.id, chat_session_id=case.chat_session_id, title=title_of(case),
        category=category_from(case.case_summary), specialization=case.specialization,
        consent_status=case.consent_status, referral_status=case.referral_status,
        created_at=case.created_at, updated_at=case.updated_at, consented_at=case.consented_at,
    )


def to_case_out(case: CaseReferral) -> CaseOut:
    return CaseOut(**to_list_item(case).model_dump(), case_summary=case.case_summary,
                   sections=parse_summary(case.case_summary))


def get_case(db: Session, user: User, case_id: int) -> CaseReferral:
    """Return the case ONLY if it belongs to this client."""
    case = db.scalars(select(CaseReferral).where(
        CaseReferral.id == case_id, CaseReferral.user_id == user.id)).first()
    if case is None:
        raise NotFound("Case not found.")
    return case


def list_cases(db: Session, user: User) -> list[CaseReferral]:
    return list(db.scalars(select(CaseReferral).where(CaseReferral.user_id == user.id)
                           .order_by(CaseReferral.created_at.desc())))


def generate(db: Session, user: User, chat_id: str) -> CaseReferral:
    """Create (or refresh, while consent is still pending) the summary for a conversation."""
    chat = chat_service.get_chat(db, user, chat_id)
    latest = db.scalars(select(CaseReferral).where(
        CaseReferral.chat_session_id == chat.id, CaseReferral.user_id == user.id)
        .order_by(CaseReferral.id.desc())).first()
    if latest and latest.consent_status == "granted":
        raise BadRequest("This conversation has already been shared. "
                         "Start a new conversation for a new legal issue.")
    messages = transcript.clean_messages(chat.agno_session_id, user.id)
    if not any(m["role"] == "user" for m in messages):
        raise BadRequest("Send at least one message in this conversation first.")

    try:
        data = agno_bridge.case_module().generate_case_summary(str(user.id), chat.agno_session_id)
    except Exception:
        log.exception("Summary generation failed")
        raise ServiceUnavailable("The summary could not be generated. Please try again in a moment.")

    summary = data["case_summary"]
    pending = db.scalars(select(CaseReferral).where(
        CaseReferral.chat_session_id == chat.id, CaseReferral.user_id == user.id,
        CaseReferral.consent_status == "pending").order_by(CaseReferral.id.desc())
        .with_for_update()).first()
    if pending:  # refresh the same pending case instead of creating a duplicate
        pending.case_summary = summary
        pending.case_title = title_from(summary)
        pending.specialization = None      # must be matched again for the new text
        case = pending
    else:
        case = CaseReferral(
            user_id=user.id, chat_session_id=chat.id, agno_session_id=chat.agno_session_id,
            case_summary=summary, case_title=title_from(summary),
            consent_status="pending", referral_status="awaiting_consent")
        db.add(case)
    db.commit()
    db.refresh(case)
    return case


def update_text(db: Session, user: User, case_id: int, new_text: str) -> CaseReferral:
    """Edit the SUMMARY only, and only while consent is pending. The transcript is untouched."""
    case = db.scalars(select(CaseReferral).where(
        CaseReferral.id == case_id, CaseReferral.user_id == user.id).with_for_update()).first()
    if case is None:
        raise NotFound("Case not found.")
    if case.consent_status != "pending":
        raise BadRequest("This summary can no longer be edited.")
    new_text = new_text.strip()
    if not new_text:
        raise BadRequest("The summary cannot be empty.")
    case.case_summary = new_text
    case.case_title = title_from(new_text)
    case.specialization = None             # text changed -> match again
    db.commit()
    db.refresh(case)
    return case


def latest_for_chat(db: Session, user: User, chat_id: str) -> CaseReferral | None:
    chat = chat_service.get_chat(db, user, chat_id)
    return db.scalars(select(CaseReferral).where(
        CaseReferral.chat_session_id == chat.id, CaseReferral.user_id == user.id)
        .order_by(CaseReferral.id.desc())).first()
