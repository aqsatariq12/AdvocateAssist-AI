import streamlit as st

from components.cards import (badge, empty_state, page_header, preview_banner,
                              render, status_badge, table_header)
from components.cards import CONSENT_BADGES, REFERRAL_BADGES
from config import PREVIEW_MODE
from state import go

COLUMNS = ["Case title", "Legal category", "Date created", "Referral status", "Consent", ""]


def render_page():
    page_header("My Cases", "Track your case summaries, consent decisions and referrals.", eyebrow="Cases")

    if PREVIEW_MODE:
        preview_banner("Your real cases are connected in Phase 6 and 7.")

    table_header(COLUMNS)
    empty_state("No cases yet",
                "When you generate a case summary from a conversation, it will be listed here.",
                "folder")
    st.button("Start a conversation", type="primary", on_click=go,
              args=("legal_assistant",), key="cases_start")

    with st.expander("Status guide"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Consent**")
            render(" ".join(status_badge("consent", k) for k in CONSENT_BADGES))
        with c2:
            st.markdown("**Referral**")
            render(" ".join(status_badge("referral", k) for k in REFERRAL_BADGES))
