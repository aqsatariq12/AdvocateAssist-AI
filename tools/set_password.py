"""Set a new password for an existing user (for example your test users 2 and 3).

Run from the project root:
    python tools/set_password.py someone@example.com
"""
import getpass
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
logging.disable(logging.CRITICAL)

from sqlalchemy import func, select  # noqa: E402

from backend.core.database import SessionLocal  # noqa: E402
from backend.core.security import hash_password  # noqa: E402
from backend.models import User  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("Usage: python tools/set_password.py someone@example.com")
email = sys.argv[1].strip().lower()
password = getpass.getpass("New password (min. 8 characters): ")
if password != getpass.getpass("Repeat password: "):
    sys.exit("Passwords do not match. Nothing was changed.")
if not 8 <= len(password.encode("utf-8")) <= 72:
    sys.exit("The password must be 8 to 72 characters. Nothing was changed.")

with SessionLocal() as db:
    user = db.scalars(select(User).where(func.lower(User.email) == email)).first()
    if user is None:
        sys.exit(f"No user found with email {email}.")
    user.password_hash = hash_password(password)
    db.commit()
print("Password updated.")
