import streamlit as st

from components.cards import (CONSENT_BADGES, REFERRAL_BADGES, empty_state, fmt_date, notice,
                              page_header, render, status_badge, table_header)
from components.errors import friendly_errors
from services import admin_service

COLUMNS = ["Referral ID", "Client", "Specialization", "Consent", "Referral status", "Created"]
WEIGHTS = [1, 1, 2, 1.3, 1.6, 1.2]


def render_page():
    admin_id = st.session_state.user["id"]
    page_header("Referrals", "Monitor referral progress across the platform.", eyebrow="Administration")
    notice("For client privacy, this screen shows <b>status information only</b>. "
           "Summaries and conversation transcripts are visible only to the client and the "
           "advocate who received the referral.", "lock", "gold")

    rows = []
    with friendly_errors():
        rows = admin_service.list_referrals(admin_id)

    table_header(COLUMNS, WEIGHTS)
    if not rows:
        empty_state("No referrals yet", "Referrals created by clients will be listed here.", "inbox")
    for r in rows:
        with st.container(key=f"row_aref_{r['id']}"):
            c = st.columns(WEIGHTS, vertical_alignment="center")
            c[0].write(f"#{r['id']}")
            c[1].write(f"User {r['user_id']}")
            c[2].write(r["specialization"] or "—")
            c[3].markdown(status_badge("consent", r["consent_status"]), unsafe_allow_html=True)
            c[4].markdown(status_badge("referral", r["referral_status"]), unsafe_allow_html=True)
            c[5].write(fmt_date(r["created_at"]))

    with st.expander("Status guide"):
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Consent**")
            render(" ".join(status_badge("consent", k) for k in CONSENT_BADGES))
        with g2:
            st.markdown("**Referral**")
            render(" ".join(status_badge("referral", k) for k in REFERRAL_BADGES))
