import streamlit as st

from components.cards import empty_state, fmt_date, page_header, status_badge, table_header
from components.errors import friendly_errors
from services import auth_service, referral_service
from state import open_case
from views.advocate_home import pending_notice

COLUMNS = ["Referral ID", "Case title", "Specialization", "Date received", "Status", ""]
WEIGHTS = [1, 2.4, 1.8, 1.3, 1.3, 1.0]


def render_page():
    user = st.session_state.user
    page_header("Case Referrals", "Cases that clients have agreed to share with you.", eyebrow="Referrals")

    if not auth_service.is_advocate_approved(user["id"]):
        pending_notice()
        return

    rows = []
    with friendly_errors():
        rows = referral_service.list_for_advocate(user["id"])

    table_header(COLUMNS, WEIGHTS)
    if not rows:
        empty_state("No referrals yet",
                    "Only referrals that a client has authorized and that are assigned to you are shown here.",
                    "inbox")
    for r in rows:
        with st.container(key=f"row_ref_{r['id']}"):
            c = st.columns(WEIGHTS, vertical_alignment="center")
            c[0].markdown(f"**#{r['id']}**")
            c[1].write(r["title"])
            c[2].write(r["specialization"] or "—")
            c[3].write(fmt_date(r["received_at"]))
            c[4].markdown(status_badge("referral", r["referral_status"]), unsafe_allow_html=True)
            c[5].button("View case", key=f"ref_view_{r['id']}", on_click=open_case,
                        args=(r["id"], "referral_detail"), use_container_width=True)
