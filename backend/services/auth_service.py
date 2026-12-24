"""Accounts: register, login, profile."""
import logging

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.core import security, throttle
from backend.core.errors import Conflict, Forbidden, Unauthorized
from backend.models import LawyerProfile, User
from backend.schemas.auth import AdvocateRegisterIn, ClientRegisterIn, LawyerProfileOut, UserOut

log = logging.getLogger(__name__)
DB_TO_UI_ROLE = {"user": "client", "lawyer": "advocate", "admin": "admin"}


def to_user_out(user: User) -> UserOut:
    profile = user.lawyer_profile
    approved = bool(
        user.role == "lawyer" and user.is_active and user.is_verified
        and profile is not None and profile.verification_status == "approved"
    )
    return UserOut(
        id=user.id, email=user.email, username=user.username,
        name=profile.full_name if profile else user.username,
        role=DB_TO_UI_ROLE.get(user.role, "client"),
        is_active=bool(user.is_active), is_verified=bool(user.is_verified),
        advocate_approved=approved, created_at=user.created_at,
        profile=LawyerProfileOut(
            full_name=profile.full_name, bar_council=profile.bar_council,
            license_number=profile.license_number, specialization=profile.specialization,
            experience_years=profile.experience_years,
            verification_status=profile.verification_status,
        ) if profile else None,
    )


def authenticate(db: Session, email: str, password: str, client_ip: str) -> User:
    key = f"{(email or '').strip().lower()}|{client_ip}"
    throttle.check(key)
    wrong = Unauthorized("Incorrect email or password.")

    user = db.scalars(select(User).where(func.lower(User.email) == key.split("|")[0])).first()
    if user is None:
        security.burn_time(password or "")
        throttle.failure(key)
        raise wrong
    if not security.verify_password(password or "", user.password_hash):
        throttle.failure(key)
        raise wrong
    if not user.is_active:
        raise Forbidden("This account has been deactivated. Please contact support.")
    throttle.success(key)
    return user


def _email_taken(db: Session, email: str) -> bool:
    return db.scalars(select(User.id).where(func.lower(User.email) == email)).first() is not None


def register_client(db: Session, data: ClientRegisterIn) -> None:
    if _email_taken(db, data.email):
        raise Conflict("An account with this email already exists.")
    db.add(User(username=data.name, email=data.email,
                password_hash=security.hash_password(data.password),
                role="user", is_active=True, is_verified=False))
    _commit(db)


def register_advocate(db: Session, data: AdvocateRegisterIn) -> None:
    if _email_taken(db, data.email):
        raise Conflict("An account with this email already exists.")
    if db.scalars(select(LawyerProfile.id).where(
            LawyerProfile.license_number == data.license_number.strip())).first():
        raise Conflict("This license number is already registered.")
    user = User(username=data.email.split("@")[0], email=data.email,
                password_hash=security.hash_password(data.password),
                role="lawyer", is_active=True, is_verified=False)
    user.lawyer_profile = LawyerProfile(
        full_name=data.name, bar_council=data.bar_council.strip(),
        license_number=data.license_number.strip(), specialization=data.specialization.strip(),
        experience_years=data.experience_years, verification_status="pending")
    db.add(user)
    _commit(db)


def _commit(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as err:   # two people registering at the same moment
        db.rollback()
        msg = str(getattr(err, "orig", err)).lower()
        if "license" in msg:
            raise Conflict("This license number is already registered.")
        raise Conflict("An account with this email already exists.")


def known_specializations(db: Session) -> list[str]:
    stmt = (select(LawyerProfile.specialization)
            .where(LawyerProfile.specialization.is_not(None), LawyerProfile.specialization != "")
            .distinct().order_by(LawyerProfile.specialization))
    return list(db.scalars(stmt))


def update_name(db: Session, user: User, name: str) -> User:
    user.username = name.strip()
    db.commit()
    return user
