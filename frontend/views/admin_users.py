import streamlit as st

from components.cards import empty_state, page_header, preview_banner, table_header
from config import PREVIEW_MODE

COLUMNS = ["Username", "Email", "Role", "Active", "Email verified", "Joined"]


def render_page():
    page_header("Users", "Manage client, advocate and administrator accounts.", eyebrow="Administration")
    if PREVIEW_MODE:
        preview_banner("The user list is connected in a later phase.")

    f1, f2, f3 = st.columns([2, 1, 1])
    f1.text_input("Search", placeholder="Search by username or email", disabled=True,
                  label_visibility="collapsed", key="usr_search")
    f2.selectbox("Role", ["All roles", "Clients", "Advocates", "Administrators"], disabled=True,
                 label_visibility="collapsed", key="usr_role")
    f3.selectbox("Status", ["All statuses", "Active", "Deactivated"], disabled=True,
                 label_visibility="collapsed", key="usr_status")

    table_header(COLUMNS)
    empty_state("No users to show", "Registered accounts will be listed here.", "users")
    st.button("Deactivate account", disabled=True, key="usr_deactivate")
    st.caption("Deactivating an account stops that person from signing in. It does not delete their data.")
