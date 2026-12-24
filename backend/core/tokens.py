"""Login tokens (JWT). The token only says WHO you are; role and permissions are read from the database."""
import logging
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv

from backend.core.config import ROOT
from backend.core.errors import Unauthorized

load_dotenv(ROOT / ".env")
SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    SECRET = secrets.token_urlsafe(48)
    logging.getLogger("uvicorn.error").warning(
        "SECRET_KEY is not set in .env: everyone is signed out whenever the API restarts.")
HOURS = int(os.getenv("TOKEN_HOURS", "12"))


def create_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=HOURS)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET, algorithm="HS256")


def read_token(token: str) -> int:
    try:
        return int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise Unauthorized("Your session has expired. Please sign in again.")
