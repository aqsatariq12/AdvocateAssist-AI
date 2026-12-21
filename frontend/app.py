"""Advocate Assistant - Streamlit entry point.

Run from the project root:   streamlit run frontend/app.py
"""
from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Advocate Assistant",
    page_icon=":material/balance:",
    layout="wide",
    initial_sidebar_state="expanded",
)

from components.sidebar import render_sidebar
from config import CLIENT_NAV, ADVOCATE_NAV, PARENT_PAGE, HOME_PAGE
from state import init_state
from views import (advocate_home, advocate_referrals, auth, case_summary, client_home,
                   consent, legal_assistant, my_cases, profile, referral_detail,
                   admin_home, admin_advocates, admin_users, admin_referrals)

CSS_FILE = Path(__file__).parent / "styles" / "main.css"

CLIENT_PAGES = {
    "client_home": client_home.render_page,
    "legal_assistant": legal_assistant.render_page,
    "case_summary": case_summary.render_page,
    "consent": consent.render_page,
    "my_cases": my_cases.render_page,
    "profile": profile.render_client_profile,
}
ADVOCATE_PAGES = {
    "advocate_home": advocate_home.render_page,
    "advocate_referrals": advocate_referrals.render_page,
    "referral_detail": referral_detail.render_page,
    "advocate_profile": profile.render_advocate_profile,
}
ADMIN_PAGES = {
    "admin_home": admin_home.render_page,
    "admin_advocates": admin_advocates.render_page,
    "admin_users": admin_users.render_page,
    "admin_referrals": admin_referrals.render_page,
}
ROLE_PAGES = {"client": CLIENT_PAGES, "advocate": ADVOCATE_PAGES, "admin": ADMIN_PAGES}


def load_css():
    css = CSS_FILE.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def main():
    init_state()
    load_css()

    role = st.session_state.role

    # Not logged in -> show the login page and hide the sidebar
    if role not in ROLE_PAGES:
        st.markdown(
            '<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"]'
            "{display:none}</style>",
            unsafe_allow_html=True,
        )
        auth.render_page()
        return

    pages = ROLE_PAGES[role]
    page = st.session_state.page
    # Each role can only open its own pages
    if page not in pages:
        page = HOME_PAGE[role]
        st.session_state.page = page

    render_sidebar()
    pages[page]()


main()
