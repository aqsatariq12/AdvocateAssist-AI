"""Login / registration page (visual only in Phase 2: nothing is submitted)."""
import streamlit as st

from components.cards import preview_banner, render
from components.icons import icon
from config import APP_NAME, PREVIEW_MODE
from state import enter_preview


def render_page():
    left, right = st.columns([1, 1], gap="large")

    with left:
        render(f"""
        <div class="aa-authpanel">
          <div class="aa-brand">
            <div class="aa-brand-mark">{icon("scale", 22)}</div>
            <div><b>{APP_NAME}</b><small>Legal assistance, Pakistan</small></div>
          </div>
          <h1>Understand your legal rights. Reach the right advocate.</h1>
          <p>Talk to an AI legal information assistant, review a clear summary of
          your situation, and share it with a verified advocate only when you decide to.</p>
          <ul class="aa-points">
            <li><span>{icon("lock", 20)}</span>Your data is shared only with your explicit consent</li>
            <li><span>{icon("badge", 20)}</span>Referrals go only to verified advocates</li>
            <li><span>{icon("file", 20)}</span>You review the case summary before anything is sent</li>
          </ul>
        </div>""")

    with right:
        render('<div class="aa-authhead"><h2>Welcome</h2>'
               '<p>Sign in or create an account to continue.</p></div>')

        account_type = st.segmented_control(
            "I am a", ["Client", "Advocate"], default="Client",
            key="auth_account_type", label_visibility="collapsed",
        ) or "Client"
        is_advocate = account_type == "Advocate"

        tab_in, tab_up = st.tabs(["Sign in", "Create account"])

        with tab_in:
            with st.form("login_form"):
                st.text_input("Email", placeholder="name@example.com", key="login_email")
                st.text_input("Password", type="password", key="login_password")
                submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
            st.caption("Administrator accounts are created by the platform team, not through registration.")
            if submitted:
                st.info("Sign-in is connected in Phase 3. Nothing was submitted.")

        with tab_up:
            with st.form("register_form"):
                st.text_input("Full name", key="reg_name")
                st.text_input("Email", placeholder="name@example.com", key="reg_email")
                c1, c2 = st.columns(2)
                c1.text_input("Password", type="password", key="reg_pw")
                c2.text_input("Confirm password", type="password", key="reg_pw2")
                if is_advocate:
                    c3, c4 = st.columns(2)
                    c3.text_input("Bar council", key="reg_bar")
                    c4.text_input("License number", key="reg_license")
                    c5, c6 = st.columns([2, 1])
                    c5.text_input("Specialization", key="reg_spec")
                    c6.number_input("Years of experience", min_value=0, max_value=70, step=1, key="reg_exp")
                    st.caption("Advocate accounts must be verified before receiving referrals.")
                created = st.form_submit_button(
                    f"Create {account_type.lower()} account", type="primary", use_container_width=True)
            if created:
                st.info("Registration is connected in Phase 3. Nothing was submitted.")

        if PREVIEW_MODE:
            st.divider()
            preview_banner("Real login is not connected yet. Use these buttons to look at the screens.")
            b1, b2 = st.columns(2)
            b1.button("Preview client area", use_container_width=True,
                      on_click=enter_preview, args=("client",), key="prev_client")
            b2.button("Preview advocate area", use_container_width=True,
                      on_click=enter_preview, args=("advocate",), key="prev_adv")
            st.button("Preview admin area", use_container_width=True,
                      on_click=enter_preview, args=("admin",), key="prev_admin")
