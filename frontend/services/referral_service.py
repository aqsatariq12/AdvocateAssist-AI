"""Matching, consent and referrals, through the API."""
from services import api


def available_specializations() -> list:
    return api.call("GET", "/specializations/available")


def match_case(user_id: int, referral_id: int) -> dict:
    return api.call("POST", f"/cases/{int(referral_id)}/match", timeout=120)


def submit_decision(user_id: int, referral_id: int, decision: str) -> dict:
    return api.call("POST", f"/cases/{int(referral_id)}/consent", json={"decision": decision}, timeout=180)


def deliver_referral(user_id: int, referral_id: int) -> dict:
    return api.call("POST", f"/cases/{int(referral_id)}/deliver", timeout=180)


def list_for_advocate(advocate_id: int) -> list:
    return api.call("GET", "/advocate/referrals")


def get_for_advocate(advocate_id: int, referral_id: int) -> dict:
    return api.call("GET", f"/advocate/referrals/{int(referral_id)}")
