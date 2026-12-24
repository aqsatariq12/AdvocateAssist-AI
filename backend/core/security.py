"""Password hashing (bcrypt)."""
import bcrypt

_DUMMY_HASH = bcrypt.hashpw(b"not-a-real-password", bcrypt.gensalt(12))


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(12)).decode("utf-8")


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8"))
    except (ValueError, AttributeError):
        return False  # e.g. the placeholder hashes of old test users


def burn_time(password: str) -> None:
    """Spend the same time as a real check, so unknown e-mails cannot be detected by timing."""
    bcrypt.checkpw(password.encode("utf-8")[:72], _DUMMY_HASH)
