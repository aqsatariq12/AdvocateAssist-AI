"""Shared FastAPI dependencies: database session and "who is calling?"."""
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.core.errors import Unauthorized
from backend.core.tokens import read_token
from backend.models import User
from backend.services import access

bearer = HTTPBearer(auto_error=False)
DB = Annotated[Session, Depends(get_db)]


def _user_id(cred: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> int:
    if cred is None:
        raise Unauthorized("Please sign in.")
    return read_token(cred.credentials)


UserId = Annotated[int, Depends(_user_id)]


def _any_user(db: DB, user_id: UserId) -> User:
    return access.current_user(db, user_id)


def _client(db: DB, user_id: UserId) -> User:
    return access.require_client(db, user_id)


def _advocate(db: DB, user_id: UserId) -> User:
    return access.require_approved_advocate(db, user_id)


def _admin(db: DB, user_id: UserId) -> User:
    return access.require_admin(db, user_id)


CurrentUser = Annotated[User, Depends(_any_user)]
Client = Annotated[User, Depends(_client)]
Advocate = Annotated[User, Depends(_advocate)]
Admin = Annotated[User, Depends(_admin)]
