"""Which advocates can receive a case, and which specialization fits it."""
import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.agents import matching_agent
from backend.core.errors import BadRequest, ServiceUnavailable
from backend.models import CaseReferral, LawyerProfile, User
from backend.schemas.case import MatchOut
from backend.services import summary_service
from backend.models.referral_recipient import ReferralRecipient
log = logging.getLogger(__name__)


def _eligible_filters():
    """Active + verified + approved advocates (same rules as your get_authorized_advocate)."""
    return (
        User.role == "lawyer",
        User.is_active.is_(True),
        User.is_verified.is_(True),
        LawyerProfile.verification_status == "approved",
        LawyerProfile.specialization.is_not(None),
        LawyerProfile.specialization != "",
    )


def available_specializations(db: Session) -> list[str]:
    stmt = (
        select(LawyerProfile.specialization)
        .join(User, User.id == LawyerProfile.user_id)
        .where(*_eligible_filters())
        .distinct()
        .order_by(LawyerProfile.specialization)
    )
    return list(db.scalars(stmt))


def pick_advocates(db: Session, specialization: str, limit: int = 5) -> list[User]:
    """Up to five eligible advocates, fewest open cases first."""
    load = (
        select(ReferralRecipient.advocate_id, func.count().label("n"))
        .join(CaseReferral, CaseReferral.id == ReferralRecipient.referral_id)
        .where(CaseReferral.referral_status == "matched")
        .group_by(ReferralRecipient.advocate_id)
        .subquery()
    )
    stmt = (
        select(User)
        .join(LawyerProfile, LawyerProfile.user_id == User.id)
        .outerjoin(load, load.c.advocate_id == User.id)
        .where(*_eligible_filters(), LawyerProfile.specialization == specialization)
        .order_by(func.coalesce(load.c.n, 0), User.id)
        .limit(limit)
    )
    return list(db.scalars(stmt).unique())


def _case_text(case: CaseReferral) -> str:
    sections = summary_service.parse_summary(case.case_summary)
    wanted = ["Case Title", "Legal Category", "Problem Description", "Key Facts",
              "Legal Assistance Requested"]
    parts = [f"{name}: {sections[name]}" for name in wanted if sections.get(name)]
    return "\n".join(parts) or case.case_summary[:3000]


def match_case(db: Session, case: CaseReferral) -> MatchOut:
    """Ask the matching agent. Saves the chosen specialization on the case (while consent is pending)."""
    if case.consent_status != "pending":
        raise BadRequest("A decision has already been recorded for this case.")

    options = available_specializations(db)
    if not options:
        case.specialization = None
        db.commit()
        return MatchOut(specialization=None, available=False,
                        reason="No verified advocate is available on the platform yet.")
    try:
        chosen, reason = matching_agent.choose(_case_text(case), options)
    except Exception:
        log.exception("Matching agent failed")
        raise ServiceUnavailable("The matching service is not available right now. Please try again.")

    case.specialization = chosen
    db.commit()
    return MatchOut(
        specialization=chosen,
        reason=reason,
        available=chosen is not None,
    )
