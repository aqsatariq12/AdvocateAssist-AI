"""Consent and referral sending (client side) + referral viewing (advocate side).

Rules (same as your original consent logic):
  * nothing is sent unless consent_status = 'granted' with the right scope
  * nothing is sent when a page opens - only when the client clicks a button
  * every function checks that the case belongs to the client / is assigned to the advocate
"""
import logging
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core import agno_bridge
from backend.core.errors import BadRequest, NotFound
from backend.models import CaseReferral, User
from backend.schemas.case import ConsentOut, ReferralDetail, ReferralListItem
from backend.schemas.common import MessageOut
from backend.services import matching_service, summary_service, transcript
from backend.models.referral_recipient import ReferralRecipient

log = logging.getLogger(__name__)
SCOPE = "summary_and_complete_transcript"
_now = lambda: datetime.now(timezone.utc)  # noqa: E731


def _locked_case(db: Session, user: User, case_id: int) -> CaseReferral:
    case = db.scalars(select(CaseReferral).where(
        CaseReferral.id == case_id, CaseReferral.user_id == user.id).with_for_update()).first()
    if case is None:
        raise NotFound("Case not found.")
    return case


def submit_decision(db: Session, user: User, case_id: int, decision: str) -> ConsentOut:
    """The client's explicit choice: 'granted' or 'declined'."""
    case = _locked_case(db, user, case_id)
    if case.consent_status != "pending":
        db.rollback()
        raise BadRequest("A decision has already been recorded for this case.")

    if decision == "declined":
        case.consent_status, case.consent_scope, case.consented_at = "declined", None, None
        case.referral_status, case.updated_at = "cancelled", _now()
        db.commit()
        return ConsentOut(consent="declined", sent=False)

    # granted: the specialization was chosen by the matching agent and must still be available
    if not case.specialization or case.specialization not in matching_service.available_specializations(db):
        db.rollback()
        raise BadRequest("No verified advocate is available for this case right now, "
                         "so it cannot be shared yet.")
    case.consent_status, case.consent_scope, case.consented_at = "granted", SCOPE, _now()
    case.referral_status, case.updated_at = "ready_for_matching", _now()
    db.commit()                                   # consent is saved BEFORE we try to send
    return deliver(db, user, case_id)


def deliver(db: Session, user: User, case_id: int) -> ConsentOut:
    """Send the e-mail. Also used by 'Retry sending'. Never asks for consent again, but
    REFUSES to run unless consent is already 'granted'."""
    case = _locked_case(db, user, case_id)
    status_now = case.consent_status

    def refused(message: str) -> ConsentOut:
        db.rollback()
        return ConsentOut(consent=status_now, sent=False, error=message)

    if case.referral_status == "matched":
        return refused("This case has already been sent to an advocate.")
    if case.consent_status != "granted" or case.consent_scope != SCOPE:
        return refused("Consent has not been granted for this case.")
    if case.referral_status != "ready_for_matching":
        return refused("This case is not ready to be sent.")
    if not case.specialization:
        return refused("No legal specialization has been matched to this case.")

    advocates = matching_service.pick_advocates(db, case.specialization)
    if not advocates:
        return refused("No verified advocate is available for this specialization right now.")

    sent = 0
    for advocate in advocates:
        try:
            messages = transcript.clean_messages(case.agno_session_id, case.user_id)
            agno_bridge.email_module().send_referral_email(
                advocate_email=advocate.email,
                case_summary=case.case_summary,
                transcript=transcript.to_text(messages),
                referral_id=case.id,
            )
        except Exception:
            log.exception("Referral e-mail failed")
            continue
        db.add(ReferralRecipient(referral_id=case.id, advocate_id=advocate.id))
        sent += 1

    if not sent:
        return refused("The e-mail could not be sent. Your consent is saved; you can retry.")

    case.referral_status, case.updated_at = "matched", _now()
    db.commit()
    return ConsentOut(consent="granted", sent=True)


# ---------------------------------------------------------------- advocate side
def _visible_to(advocate: User):
    return (
        CaseReferral.id.in_(select(ReferralRecipient.referral_id)
                            .where(ReferralRecipient.advocate_id == advocate.id)),
        CaseReferral.consent_status == "granted",
        CaseReferral.consent_scope == SCOPE,
        CaseReferral.referral_status.in_(("matched", "completed")),
    )


def _received(case: CaseReferral) -> datetime:
    return case.consented_at or case.created_at


def list_for_advocate(db: Session, advocate: User) -> list[ReferralListItem]:
    cases = db.scalars(select(CaseReferral).where(*_visible_to(advocate))).all()
    items = [ReferralListItem(id=c.id, title=summary_service.title_of(c), specialization=c.specialization,
                              referral_status=c.referral_status, received_at=_received(c)) for c in cases]
    return sorted(items, key=lambda i: i.received_at, reverse=True)


def detail_for_advocate(db: Session, advocate: User, case_id: int) -> ReferralDetail:
    """Summary + CLEAN transcript, only if assigned to this advocate and consent is granted."""
    case = db.scalars(select(CaseReferral).where(CaseReferral.id == case_id, *_visible_to(advocate))).first()
    if case is None:
        raise NotFound("Referral not found.")
    messages = transcript.clean_messages(case.agno_session_id, case.user_id)  # owner verified inside
    return ReferralDetail(
        id=case.id, title=summary_service.title_of(case), specialization=case.specialization,
        referral_status=case.referral_status, received_at=_received(case),
        case_summary=case.case_summary, sections=summary_service.parse_summary(case.case_summary),
        transcript=[MessageOut(**m) for m in messages],
    )
