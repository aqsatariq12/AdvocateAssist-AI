import streamlit as st

from components.cards import (field, page_header, preview_banner, render,
                              status_badge)
from config import PREVIEW_MODE


def render_client_profile():
    page_header("My Profile", "Your personal and account details.", eyebrow="Account")
    if PREVIEW_MODE:
        preview_banner("Your real profile is connected in Phase 3.")

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(key="card_pf1"):
            render('<h3 style="margin:0 0 .5rem">Personal details</h3>')
            field("Username")
            field("Email")
    with right:
        with st.container(key="card_pf2"):
            render('<h3 style="margin:0 0 .5rem">Account information</h3>')
            field("Account type", "Client")
            field("Member since")

    render('<div class="aa-sectionlabel">Edit profile</div>')
    with st.container(key="card_pf3"):
        c1, c2 = st.columns(2)
        c1.text_input("Username", disabled=True, key="pf_user")
        c2.text_input("Email", disabled=True, key="pf_email")
        st.button("Save changes", type="primary", disabled=True, key="pf_save")


def render_advocate_profile():
    page_header("Advocate Profile", "Your professional details and verification status.", eyebrow="Account")
    if PREVIEW_MODE:
        preview_banner("Your real profile is connected in Phase 8.")

    left, right = st.columns([1.6, 1], gap="large")
    with left:
        with st.container(key="card_apf1"):
            render('<h3 style="margin:0 0 .5rem">Professional details</h3>')
            field("Full name")
            field("Bar council")
            field("License number")
            field("Specialization")
            field("Years of experience")
    with right:
        with st.container(key="card_apf2"):
            render('<h3 style="margin:0 0 .8rem">Verification</h3>')
            render('<span class="aa-badge aa-grey"><i></i>Not loaded</span>')
            render('<p class="aa-card-text" style="margin-top:.8rem">Only verified advocates receive '
                   'case referrals.</p>')
