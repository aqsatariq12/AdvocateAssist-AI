import streamlit as st

from components.cards import (empty_state, notice, preview_banner, render, stat_card)
from config import PREVIEW_MODE
from state import go


def render_page():
    if PREVIEW_MODE:
        preview_banner("Screens show empty states. Real figures are connected in a later phase.")

    render("""
    <div class="aa-hero">
      <div class="aa-eyebrow">ADMINISTRATION</div>
      <h2>Platform overview</h2>
      <p>Verify advocates, manage accounts and monitor referral progress.</p>
    </div>""")

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    with c1:
        stat_card("Registered users", "—", "Not connected yet", "users")
    with c2:
        stat_card("Advocates to verify", "—", "Not connected yet", "badge")
    with c3:
        stat_card("Referrals", "—", "Not connected yet", "inbox")
    with c4:
        stat_card("Matched", "—", "Not connected yet", "check")

    render('<div class="aa-sectionlabel">Needs your attention</div>')
    empty_state("Nothing to review",
                "Advocate accounts waiting for verification will be listed here.", "badge")
    st.button("Open advocate verification", type="primary", on_click=go,
              args=("admin_advocates",), key="adm_open_verif")

    notice("<b>Privacy:</b> administrators see referral status and consent status only. "
           "Client conversation transcripts and case summaries are not shown in the admin area.",
           "lock", "gold")
