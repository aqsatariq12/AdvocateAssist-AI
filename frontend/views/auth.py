"""Login and registration (real, connected to the users table)."""
import streamlit as st

from components.cards import render
from components.errors import friendly_errors
from components.icons import icon
from config import APP_NAME
from services import auth_service
from services.errors import ServiceError
from state import login_user

OTHER = "Other (type below)"
MODES = ["Sign in", "Create account"]
REGISTER_KEYS = ["reg_name", "reg_email", "reg_pw", "reg_pw2", "reg_bar", "reg_license",
                 "reg_spec", "reg_exp", "reg_spec_other", "auth_account_type"]


def _sign_in():
    notice_text = st.session_state.pop("signup_notice", None)
    if notice_text:
        st.success(notice_text)
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="name@example.com", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
    if not submitted:
        return
    # (the "too many attempts" lock is enforced by the backend)
    try:
        user = auth_service.authenticate(email, password)
    except ServiceError as err:
        st.error(str(err))
        return
    except Exception:
        st.error("Could not sign in right now. Is the database running?")
        return
    login_user(user)
    st.rerun()


def _after_signup(email: str, message: str):
    """Back to the sign-in form with the sign-up fields emptied."""
    for key in REGISTER_KEYS:
        st.session_state.pop(key, None)
    st.session_state.login_email = email          # convenience: the e-mail is already filled in
    st.session_state.pop("login_password", None)
    st.session_state.signup_notice = message
    st.session_state.auth_mode = MODES[0]
    st.session_state.auth_mode_version += 1       # a fresh selector, so it shows "Sign in"
    st.rerun()


def _register():
    account_type = st.segmented_control(
        "Account type", ["Client", "Advocate"], default="Client",
        key="auth_account_type", label_visibility="collapsed",
    ) or "Client"
    is_advocate = account_type == "Advocate"

    specs = []
    if is_advocate:
        with friendly_errors():
            specs = auth_service.known_specializations()

    with st.form("register_form", clear_on_submit=False):
        name = st.text_input("Full name", key="reg_name")
        email = st.text_input("Email", placeholder="name@example.com", key="reg_email")
        c1, c2 = st.columns(2)
        pw = c1.text_input("Password (min. 8 characters)", type="password", key="reg_pw")
        pw2 = c2.text_input("Confirm password", type="password", key="reg_pw2")
        bar = lic = spec_choice = spec_other = exp = None
        if is_advocate:
            c3, c4 = st.columns(2)
            bar = c3.text_input("Bar council", key="reg_bar")
            lic = c4.text_input("License number", key="reg_license")
            c5, c6 = st.columns([2, 1])
            spec_choice = c5.selectbox("Specialization", specs + [OTHER], key="reg_spec")
            exp = c6.number_input("Years of experience", min_value=0, max_value=70, step=1, key="reg_exp")
            spec_other = st.text_input("If you chose Other, type your specialization", key="reg_spec_other")
            st.caption("Advocate accounts must be approved by an administrator before receiving referrals.")
        created = st.form_submit_button(f"Create {account_type.lower()} account",
                                        type="primary", use_container_width=True)
    if not created:
        return
    try:
        if is_advocate:
            spec = (spec_other or "").strip() if spec_choice == OTHER else spec_choice
            auth_service.register_advocate(name, email, pw, pw2, bar, lic, spec, exp)
            message = ("Account created. An administrator must verify your profile before you "
                       "receive referrals. You can sign in now.")
        else:
            auth_service.register_client(name, email, pw, pw2)
            message = "Account created. Please sign in with your new account."
    except ServiceError as err:
        st.error(str(err))
        return
    except Exception:
        st.error("The account could not be created right now. Please try again.")
        return
    _after_signup(email, message)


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
        st.session_state.setdefault("auth_mode", MODES[0])
        st.session_state.setdefault("auth_mode_version", 0)
        mode = st.segmented_control(
            "Sign in or create an account", MODES, default=st.session_state.auth_mode,
            key=f"auth_mode_widget_{st.session_state.auth_mode_version}",
            label_visibility="collapsed") or st.session_state.auth_mode
        st.session_state.auth_mode = mode
        if mode == MODES[0]:
            _sign_in()
            st.caption("Administrator accounts are created by the platform team.")
        else:
            _register()
