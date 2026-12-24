"""Streamlit session_state helpers (who is logged in, which page is open)."""
import streamlit as st

from config import HOME_PAGE


def init_state():
    defaults = {
        "user": None,           # logged-in user dict (from auth_service.build_user)
        "role": None,           # "client" | "advocate" | "admin"
        "page": None,           # current page key
        "active_chat": None,    # chat_sessions.id of the open conversation
        "case_ref": None,       # case_referrals.id being viewed
        "pending_prompt": None, # suggested question clicked by the user
        "chat_error": None,
        "consent_result": None,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def go(page: str):
    """Open a page (button callback). Keeps the selected case."""
    st.session_state.page = page


def nav_to(page: str):
    """Open a page from the sidebar menu (clears the selected case)."""
    st.session_state.page = page
    st.session_state.case_ref = None
    st.session_state.consent_result = None


def open_case(referral_id: int, page: str):
    st.session_state.case_ref = int(referral_id)
    st.session_state.consent_result = None
    st.session_state.page = page


def new_chat():
    st.session_state.active_chat = None


def open_chat(chat_id: str):
    st.session_state.active_chat = chat_id


def ask(question: str):
    st.session_state.pending_prompt = question


def login_user(user: dict):
    st.session_state.user = user
    st.session_state.role = user["role"]
    st.session_state.page = HOME_PAGE[user["role"]]
    st.session_state.active_chat = None
    st.session_state.case_ref = None


def sign_out():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
