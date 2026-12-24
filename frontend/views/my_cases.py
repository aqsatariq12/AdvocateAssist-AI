import streamlit as st

from components.cards import (CONSENT_BADGES, REFERRAL_BADGES, empty_state, esc, fmt_date,
                              page_header, render, status_badge, table_header)
from components.errors import friendly_errors
from services import summary_service
from state import go, open_case

COLUMNS = ["Case title", "Legal category", "Date created", "Referral status", "Consent", ""]
WEIGHTS = [2.2, 1.7, 1.2, 1.5, 1.2, 1.0]


def render_page():
    user = st.session_state.user
    page_header("My Cases", "Track your case summaries, consent decisions and referrals.", eyebrow="Cases")

    cases = []
    with friendly_errors():
        cases = summary_service.list_cases(user["id"])

    table_header(COLUMNS, WEIGHTS)
    if not cases:
        empty_state("No cases yet",
                    "When you generate a case summary from a conversation, it will be listed here.", "folder")
        st.button("Start a conversation", type="primary", on_click=go,
                  args=("legal_assistant",), key="cases_start")
    for c in cases:
        with st.container(key=f"row_case_{c['id']}"):
            cols = st.columns(WEIGHTS, vertical_alignment="center")
            cols[0].markdown(f"**{c['title']}**")
            cols[1].write(c["specialization"] or c["category"] or "—")
            cols[2].write(fmt_date(c["created_at"]))
            cols[3].markdown(status_badge("referral", c["referral_status"]), unsafe_allow_html=True)
            cols[4].markdown(status_badge("consent", c["consent_status"]), unsafe_allow_html=True)
            cols[5].button("View case", key=f"view_{c['id']}", on_click=open_case,
                           args=(c["id"], "case_summary"), use_container_width=True)

    with st.expander("Status guide"):
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Consent**")
            render(" ".join(status_badge("consent", k) for k in CONSENT_BADGES))
        with g2:
            st.markdown("**Referral**")
            render(" ".join(status_badge("referral", k) for k in REFERRAL_BADGES))
