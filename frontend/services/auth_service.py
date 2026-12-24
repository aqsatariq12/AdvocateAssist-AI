"""Accounts, through the API."""
import streamlit as st

from services import api
from services.errors import ServiceError


def authenticate(email: str, password: str) -> dict:
    data = api.call("POST", "/auth/login", json={"email": email, "password": password})
    st.session_state.api_token = data["access_token"]
    return data["user"]


def build_user(user_id: int) -> dict:
    """Fresh user info; the API identifies the user from the token."""
    return api.call("GET", "/auth/me")


def is_advocate_approved(user_id: int) -> bool:
    try:
        return build_user(user_id)["advocate_approved"]
    except ServiceError:
        return False


def register_client(name, email, password, password2) -> None:
    api.call("POST", "/auth/register/client", json={
        "name": name, "email": email, "password": password, "password_confirm": password2})


def register_advocate(full_name, email, password, password2, bar_council,
                      license_number, specialization, experience_years) -> None:
    api.call("POST", "/auth/register/advocate", json={
        "name": full_name, "email": email, "password": password, "password_confirm": password2,
        "bar_council": bar_council, "license_number": license_number,
        "specialization": specialization, "experience_years": int(experience_years or 0)})


def known_specializations() -> list:
    return api.call("GET", "/specializations/known")


def update_username(user_id: int, new_name: str) -> None:
    api.call("PATCH", "/auth/me", json={"name": new_name})
