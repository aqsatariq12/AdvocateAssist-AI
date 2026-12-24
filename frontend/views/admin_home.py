import streamlit as st

from components.cards import empty_state, notice, render, stat_card
from components.errors import friendly_errors
from services import admin_service
from state import go


def render_page():
    user = st.session_state.user
    render("""
    <div class="aa-hero">
      <div class="aa-eyebrow">ADMINISTRATION</div>
      <h2>Platform overview</h2>
      <p>Verify advocates, manage accounts and monitor referral progress.</p>
    </div>""")

    s = {"users": "—", "pending_advocates": "—", "referrals": "—", "matched": "—"}
    with friendly_errors():
        s = admin_service.stats(user["id"])

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        stat_card("Registered users", str(s["users"]), "All accounts", "users")
    with c2:
        stat_card("Advocates to verify", str(s["pending_advocates"]), "Waiting for review", "badge")
    with c3:
        stat_card("Referrals", str(s["referrals"]), "All cases", "inbox")
    with c4:
        stat_card("Sent to advocates", str(s["matched"]), "With client consent", "check")

    render('<div class="aa-sectionlabel">Needs your attention</div>')
    if s["pending_advocates"] in (0, "—"):
        empty_state("Nothing to review", "Advocate accounts waiting for verification will be listed here.", "badge")
    else:
        notice(f"<b>{s['pending_advocates']}</b> advocate account(s) are waiting for verification.", "badge", "gold")
    st.button("Open advocate verification", type="primary", on_click=go,
              args=("admin_advocates",), key="adm_open_verif")

    notice("<b>Privacy:</b> administrators see referral status and consent status only. "
           "Client conversation transcripts and case summaries are not shown in the admin area.",
           "lock", "gold")
