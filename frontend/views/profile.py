import streamlit as st

from components.cards import field, fmt_date, page_header, render, status_badge
from components.errors import friendly_errors
from services import auth_service


def render_client_profile():
    user = st.session_state.user
    page_header("My Profile", "Your personal and account details.", eyebrow="Account")

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="card_pf1"):
            render('<h3>Personal details</h3>')
            field("Name", user["username"])
            field("Email", user["email"])
    with right:
        with st.container(key="card_pf2"):
            render('<h3>Account information</h3>')
            field("Account type", "Client")
            field("Member since", fmt_date(user["created_at"]))

    render('<div class="aa-sectionlabel">Edit profile</div>')
    with st.container(key="card_pf3"):
        with st.form("profile_form"):
            new_name = st.text_input("Name", value=user["username"])
            st.text_input("Email (cannot be changed here)", value=user["email"], disabled=True)
            saved = st.form_submit_button("Save changes", type="primary")
        if saved:
            with friendly_errors():
                auth_service.update_username(user["id"], new_name)
                st.session_state.user = auth_service.build_user(user["id"])
                st.success("Profile updated.")
                st.rerun()


def render_advocate_profile():
    user = st.session_state.user
    p = user.get("profile") or {}
    page_header("Advocate Profile", "Your professional details and verification status.", eyebrow="Account")

    left, right = st.columns([1.6, 1], gap="large")
    with left:
        with st.container(key="card_apf1"):
            render('<h3>Professional details</h3>')
            field("Full name", p.get("full_name"))
            field("Email", user["email"])
            field("Bar council", p.get("bar_council"))
            field("License number", p.get("license_number"))
            field("Specialization", p.get("specialization"))
            field("Years of experience", str(p.get("experience_years")) if p.get("experience_years") is not None else "")
    with right:
        with st.container(key="card_apf2"):
            render('<h3>Verification</h3>')
            render(status_badge("verification", p.get("verification_status") or "pending"))
            render('<p class="aa-card-text" style="margin-top:.8rem">Only verified advocates receive '
                   'case referrals.</p>')
