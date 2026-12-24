"""Who is calling? Role checks that always read the DATABASE (never trust stored session data)."""
from sqlalchemy.orm import Session

from backend.core.errors import Forbidden, Unauthorized
from backend.models import User


def current_user(db: Session, user_id: int) -> User:
    user = db.get(User, int(user_id)) if user_id is not None else None
    if user is None or not user.is_active:
        raise Unauthorized("Your session has expired. Please sign in again.")
    return user


def require_client(db: Session, user_id: int) -> User:
    user = current_user(db, user_id)
    if user.role != "user":
        raise Forbidden("This action is only available to clients.")
    return user


def require_admin(db: Session, user_id: int) -> User:
    user = current_user(db, user_id)
    if user.role != "admin":
        raise Forbidden("This action is only available to administrators.")
    return user


def is_approved_advocate(user: User) -> bool:
    profile = user.lawyer_profile
    return bool(user.role == "lawyer" and user.is_verified and profile is not None
                and profile.verification_status == "approved")


def require_approved_advocate(db: Session, user_id: int) -> User:
    user = current_user(db, user_id)
    if not is_approved_advocate(user):
        raise Forbidden("Your advocate profile has not been verified yet.")
    return user
