"""Very small in-memory login throttle (per e-mail + IP)."""
import threading
import time

from backend.core.config import get_settings
from backend.core.errors import TooManyRequests

_lock = threading.Lock()
_state: dict[str, dict] = {}


def check(key: str) -> None:
    with _lock:
        entry = _state.get(key)
        if entry and entry["locked_until"] > time.time():
            wait = int(entry["locked_until"] - time.time()) + 1
            raise TooManyRequests(f"Too many attempts. Please wait {wait} seconds.")


def failure(key: str) -> None:
    settings = get_settings()
    with _lock:
        entry = _state.setdefault(key, {"count": 0, "locked_until": 0.0})
        entry["count"] += 1
        if entry["count"] >= settings.login_max_attempts:
            entry["locked_until"] = time.time() + settings.login_lock_seconds
            entry["count"] = 0


def success(key: str) -> None:
    with _lock:
        _state.pop(key, None)
