"""Streamlit session_state helpers (who is logged in, which page is open)."""
import streamlit as st

from config import HOME_PAGE


def init_state():
    defaults = {
        "user": None,         # logged-in user (set in Phase 3)
        "role": None,         # "client" or "advocate"
        "page": None,         # current page key
        "preview": False,     # True while in Phase 2 design-preview mode
        "active_chat": None,  # active chat session (Phase 4)
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def go(page: str):
    """Open a page. Used as a button on_click callback."""
    st.session_state.page = page


def enter_preview(role: str):
    st.session_state.role = role
    st.session_state.preview = True
    st.session_state.user = None
    st.session_state.page = HOME_PAGE[role]


def sign_out():
    for key in ("user", "role", "page", "active_chat"):
        st.session_state[key] = None
    st.session_state.preview = False
