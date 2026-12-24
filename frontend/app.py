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
from config import HOME_PAGE
from services import auth_service, health
from state import init_state, sign_out
from views import (admin_advocates, admin_home, admin_referrals, admin_users, advocate_home,
                   advocate_referrals, auth, case_summary, client_home, consent, legal_assistant,
                   my_cases, profile, referral_detail)

CSS_FILE = Path(__file__).parent / "styles" / "main.css"

ROLE_PAGES = {
    "client": {
        "client_home": client_home.render_page,
        "legal_assistant": legal_assistant.render_page,
        "case_summary": case_summary.render_page,
        "consent": consent.render_page,
        "my_cases": my_cases.render_page,
        "profile": profile.render_client_profile,
    },
    "advocate": {
        "advocate_home": advocate_home.render_page,
        "advocate_referrals": advocate_referrals.render_page,
        "referral_detail": referral_detail.render_page,
        "advocate_profile": profile.render_advocate_profile,
    },
    "admin": {
        "admin_home": admin_home.render_page,
        "admin_advocates": admin_advocates.render_page,
        "admin_users": admin_users.render_page,
        "admin_referrals": admin_referrals.render_page,
    },
}


def load_css():
    css = CSS_FILE.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def main():
    init_state()
    load_css()

    problem = health.check_database()
    if problem:
        st.error(problem)
        st.stop()

    user = st.session_state.user
    if user is None:
        st.markdown(
            '<style>[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"]'
            "{display:none}</style>",
            unsafe_allow_html=True,
        )
        auth.render_page()
        return

    # Re-check the account in the database on every page load:
    # a deactivated user is signed out, and the role always comes from the database.
    try:
        fresh = auth_service.build_user(user["id"])
    except Exception:
        fresh = None
    if not fresh or not fresh["is_active"]:
        sign_out()
        st.rerun()
    st.session_state.user = fresh
    st.session_state.role = role = fresh["role"]

    pages = ROLE_PAGES[role]
    page = st.session_state.page
    if page not in pages:  # a role can only open its own pages
        page = st.session_state.page = HOME_PAGE[role]

    # one address per page
    names = {"referral_detail": "advocate-referral"}
    table = {
        key: st.Page(func, title=key.replace("_", " ").title(),
                     url_path=names.get(key, key.replace("_", "-")))
        for key, func in pages.items()
    }
    current = st.navigation(list(table.values()), position="hidden")
    if current.url_path != table[page].url_path:
        st.switch_page(table[page])

    # show the case number in the address
    if page == "referral_detail" and st.session_state.case_ref:
        st.query_params["id"] = st.session_state.case_ref

    render_sidebar()
    current.run()


main()
