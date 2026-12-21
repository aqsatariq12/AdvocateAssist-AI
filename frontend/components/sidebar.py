"""Left navigation bar (changes with the user's role)."""
import streamlit as st

from components.cards import esc, render
from components.icons import icon
from config import ADMIN_NAV, ADVOCATE_NAV, APP_NAME, CLIENT_NAV, PARENT_PAGE
from state import go, sign_out


def render_sidebar():
    role = st.session_state.role
    nav = {"client": CLIENT_NAV, "advocate": ADVOCATE_NAV, "admin": ADMIN_NAV}[role]
    current = st.session_state.page
    current = PARENT_PAGE.get(current, current)

    user = st.session_state.user or {}
    name = user.get("name") or f"Preview {role}"
    role_label = {"client": "Client account", "advocate": "Advocate account",
                  "admin": "Administrator"}[role]

    with st.sidebar:
        render(f"""
        <div class="aa-brand">
          <div class="aa-brand-mark">{icon("scale", 22)}</div>
          <div><b>{esc(APP_NAME)}</b><small>Legal assistance, Pakistan</small></div>
        </div>
        <div class="aa-userchip">
          <div class="aa-avatar">{esc(name[:1].upper())}</div>
          <div><b>{esc(name)}</b><small>{role_label}</small></div>
        </div>
        <div class="aa-navlabel">MENU</div>""")

        for key, label, material_icon in nav:
            st.button(
                label,
                key=f"nav_{key}",
                icon=material_icon,
                type="primary" if key == current else "secondary",
                use_container_width=True,
                on_click=go,
                args=(key,),
            )

        render('<div class="aa-nav-spacer"></div>')
        st.button("Sign out", key="nav_signout", icon=":material/logout:",
                  use_container_width=True, on_click=sign_out)
        render('<div class="aa-sidefoot">General legal information only.<br>Not a substitute for a lawyer.</div>')
