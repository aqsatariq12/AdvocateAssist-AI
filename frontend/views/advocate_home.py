import streamlit as st

from components.cards import (card_title, empty_state, page_header, preview_banner,
                              render, stat_card)
from config import PREVIEW_MODE
from state import go


def render_page():
    if PREVIEW_MODE:
        preview_banner("Screens show empty states. Real referrals arrive in Phase 8.")

    render("""
    <div class="aa-hero">
      <div class="aa-eyebrow">ADVOCATE DASHBOARD</div>
      <h2>Welcome to your dashboard</h2>
      <p>Review case referrals that clients have explicitly agreed to share with you.</p>
    </div>""")

    s1, s2 = st.columns(2, gap="large")
    with s1:
        stat_card("Referrals received", "—", "Connected in Phase 8", "inbox")
    with s2:
        with st.container(key="card_verif"):
            card_title("Profile verification", "Only verified advocates receive referrals.", "badge")
            render('<span class="aa-badge aa-grey"><i></i>Not loaded</span>')

    render('<div class="aa-sectionlabel">Recent assigned cases</div>')
    empty_state("No referrals yet",
                "Cases shared with you after client consent will appear here.", "inbox")
    st.button("Open case referrals", type="primary", on_click=go,
              args=("advocate_referrals",), key="adv_open_ref")
