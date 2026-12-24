"""Case summaries, through the API."""
from backend.core.summary_parser import parse_summary  # noqa: F401  (plain text helper)
from services import api


def get_referral(user_id: int, referral_id: int) -> dict:
    return api.call("GET", f"/cases/{int(referral_id)}")


def list_cases(user_id: int) -> list:
    return api.call("GET", "/cases")


def latest_for_chat(user_id: int, chat_id) -> dict | None:
    return api.call("GET", f"/chats/{chat_id}/case")


def generate_summary(user_id: int, chat_id) -> int:
    return api.call("POST", f"/chats/{chat_id}/summary", timeout=180)["id"]


def update_summary_text(user_id: int, referral_id: int, new_text: str) -> None:
    api.call("PUT", f"/cases/{int(referral_id)}/summary", json={"case_summary": new_text})
