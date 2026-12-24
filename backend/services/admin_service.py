"""Admin actions (the routers already require the admin role)."""

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from backend.core.errors import BadRequest, NotFound
from backend.models import CaseReferral, LawyerProfile, User
from backend.schemas.admin import AdvocateAdminOut, ReferralAdminOut, StatsOut, UserAdminOut


def stats(db: Session) -> StatsOut:
    count = lambda stmt: db.scalar(stmt) or 0  # noqa: E731
    return StatsOut(
        users=count(select(func.count(User.id))),
        pending_advocates=count(select(func.count(LawyerProfile.id)).where(
            LawyerProfile.verification_status == "pending")),
        referrals=count(select(func.count(CaseReferral.id))),
        matched=count(select(func.count(CaseReferral.id)).where(CaseReferral.referral_status == "matched")),
    )


def list_advocates(db: Session, status: str) -> list[AdvocateAdminOut]:
    rows = db.execute(
        select(LawyerProfile, User.email).join(User, User.id == LawyerProfile.user_id)
        .where(LawyerProfile.verification_status == status).order_by(LawyerProfile.created_at.desc())
    ).all()
    return [AdvocateAdminOut(
        user_id=p.user_id, full_name=p.full_name, email=email, bar_council=p.bar_council,
        license_number=p.license_number, specialization=p.specialization,
        experience_years=p.experience_years, verification_status=p.verification_status or "pending",
    ) for p, email in rows]


def set_verification(db: Session, advocate_user_id: int, decision: str) -> None:
    """approved -> verification_status='approved' AND users.is_verified=TRUE (both are needed
    for matching). rejected -> 'rejected' and is_verified=FALSE."""
    profile = db.scalars(select(LawyerProfile).where(LawyerProfile.user_id == advocate_user_id)).first()
    user = db.get(User, advocate_user_id)
    if profile is None or user is None or user.role != "lawyer":
        raise NotFound("Advocate not found.")
    profile.verification_status = decision
    user.is_verified = decision == "approved"
    db.commit()


def list_users(db: Session, search: str = "", role: str = "all", active: str = "all") -> list[UserAdminOut]:
    stmt = select(User)
    if search.strip():
        like = f"%{search.strip().lower()}%"
        stmt = stmt.where(func.lower(User.username).like(like) | func.lower(User.email).like(like))
    if role in ("user", "lawyer", "admin"):
        stmt = stmt.where(User.role == role)
    if active in ("active", "inactive"):
        stmt = stmt.where(User.is_active.is_(active == "active"))
    rows = db.scalars(stmt.order_by(User.id).limit(300)).unique().all()
    return [UserAdminOut(id=u.id, username=u.username, email=u.email, role=u.role,
                         is_active=bool(u.is_active), is_verified=bool(u.is_verified),
                         created_at=u.created_at) for u in rows]


def set_active(db: Session, admin: User, user_id: int, active: bool) -> None:
    if user_id == admin.id:
        raise BadRequest("You cannot deactivate your own account.")
    user = db.get(User, user_id)
    if user is None:
        raise NotFound("User not found.")
    user.is_active = active
    db.commit()


def list_referrals(db: Session) -> list[ReferralAdminOut]:
    """STATUS INFORMATION ONLY - never the summary text or the transcript."""
    rows = db.scalars(select(CaseReferral).order_by(CaseReferral.created_at.desc()).limit(300)).all()
    return [ReferralAdminOut(id=c.id, user_id=c.user_id, specialization=c.specialization,
                             consent_status=c.consent_status, referral_status=c.referral_status,
                             created_at=c.created_at) for c in rows]
