"""Admin actions, through the API."""
from services import api


def stats(admin_id: int) -> dict:
    return api.call("GET", "/admin/stats")


def list_advocates(admin_id: int, status: str) -> list:
    return api.call("GET", "/admin/advocates", params={"status": status})


def set_verification(admin_id: int, advocate_user_id: int, decision: str) -> None:
    api.call("PATCH", f"/admin/advocates/{int(advocate_user_id)}/verification", json={"decision": decision})


def list_users(admin_id: int, search: str = "", role: str = "all", active: str = "all") -> list:
    return api.call("GET", "/admin/users", params={"search": search, "role": role, "active": active})


def set_active(admin_id: int, user_id: int, active: bool) -> None:
    api.call("PATCH", f"/admin/users/{int(user_id)}/active", json={"active": bool(active)})


def list_referrals(admin_id: int) -> list:
    return api.call("GET", "/admin/referrals")
