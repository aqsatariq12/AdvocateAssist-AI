import streamlit as st

from components.cards import badge, empty_state, fmt_date, page_header, table_header
from components.errors import friendly_errors
from services import admin_service

COLUMNS = ["Username", "Email", "Role", "Active", "Joined", ""]
WEIGHTS = [1.6, 2.4, 1.1, 1.0, 1.2, 1.4]
ROLE_LABEL = {"user": "Client", "lawyer": "Advocate", "admin": "Administrator"}
ROLE_FILTER = {"All roles": "all", "Clients": "user", "Advocates": "lawyer", "Administrators": "admin"}
ACTIVE_FILTER = {"All statuses": "all", "Active": "active", "Deactivated": "inactive"}


def render_page():
    admin_id = st.session_state.user["id"]
    page_header("Users", "Manage client, advocate and administrator accounts.", eyebrow="Administration")

    f1, f2, f3 = st.columns([2, 1, 1])
    search = f1.text_input("Search", placeholder="Search by username or email",
                           label_visibility="collapsed", key="usr_search")
    role = f2.selectbox("Role", list(ROLE_FILTER), label_visibility="collapsed", key="usr_role")
    active = f3.selectbox("Status", list(ACTIVE_FILTER), label_visibility="collapsed", key="usr_status")

    rows = []
    with friendly_errors():
        rows = admin_service.list_users(admin_id, search, ROLE_FILTER[role], ACTIVE_FILTER[active])

    table_header(COLUMNS, WEIGHTS)
    if not rows:
        empty_state("No users to show", "Registered accounts will be listed here.", "users")
    for u in rows:
        with st.container(key=f"row_user_{u['id']}"):
            c = st.columns(WEIGHTS, vertical_alignment="center")
            c[0].write(u["username"])
            c[1].write(u["email"])
            c[2].write(ROLE_LABEL.get(u["role"], u["role"]))
            c[3].markdown(badge("Active", "green") if u["is_active"] else badge("Deactivated", "red"),
                          unsafe_allow_html=True)
            c[4].write(fmt_date(u["created_at"]))
            label = "Deactivate" if u["is_active"] else "Activate"
            if c[5].button(label, key=f"act_{u['id']}", disabled=u["id"] == admin_id,
                           use_container_width=True):
                with friendly_errors():
                    admin_service.set_active(admin_id, u["id"], not u["is_active"])
                    st.rerun()
    st.caption("Deactivating an account stops that person from signing in. It does not delete their data.")
