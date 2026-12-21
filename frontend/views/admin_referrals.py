import streamlit as st

from components.cards import (CONSENT_BADGES, REFERRAL_BADGES, empty_state, notice,
                              page_header, preview_banner, render, status_badge, table_header)
from config import PREVIEW_MODE

COLUMNS = ["Referral ID", "Client", "Specialization", "Consent", "Referral status", "Created"]


def render_page():
    page_header("Referrals", "Monitor referral progress across the platform.", eyebrow="Administration")
    if PREVIEW_MODE:
        preview_banner("The referral list is connected in a later phase.")

    notice("For client privacy, this screen shows <b>status information only</b>. "
           "Summaries and conversation transcripts are visible only to the client and the "
           "advocate who received the referral.", "lock", "gold")

    table_header(COLUMNS)
    empty_state("No referrals yet", "Referrals created by clients will be listed here.", "inbox")

    with st.expander("Status guide"):
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Consent**")
            render(" ".join(status_badge("consent", k) for k in CONSENT_BADGES))
        with c2:
            st.markdown("**Referral**")
            render(" ".join(status_badge("referral", k) for k in REFERRAL_BADGES))
