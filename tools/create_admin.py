"""Create (or promote) an administrator account.

Run from the project root:
    python tools/create_admin.py
You will be asked for an email, a name and a password (the password is typed hidden).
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

email = input("Admin email: ").strip().lower()
name = input("Admin name: ").strip() or "Administrator"
password = getpass.getpass("Password (min. 8 characters): ")
if password != getpass.getpass("Repeat password: "):
    sys.exit("Passwords do not match. Nothing was changed.")
if not 8 <= len(password.encode("utf-8")) <= 72:
    sys.exit("The password must be 8 to 72 characters. Nothing was changed.")

with SessionLocal() as db:
    user = db.scalars(select(User).where(func.lower(User.email) == email)).first()
    if user:
        answer = input(f"{email} already exists (role: {user.role}). "
                       "Make it an admin and reset its password? (yes/no): ")
        if answer.strip().lower() != "yes":
            sys.exit("Nothing was changed.")
        user.role, user.is_active, user.is_verified = "admin", True, True
        user.password_hash = hash_password(password)
    else:
        db.add(User(username=name, email=email, password_hash=hash_password(password),
                    role="admin", is_active=True, is_verified=True))
    db.commit()
print("Done. You can now sign in as", email)
