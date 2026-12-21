import streamlit as st

from components.cards import notice, page_header, preview_banner, render, summary_grid
from config import PREVIEW_MODE
from state import go


def render_page():
    page_header("Referral Details", "Case information shared with you by the client.", eyebrow="Referral")
    if PREVIEW_MODE:
        preview_banner("Real referral data is connected in Phase 8.")

    notice("This information is confidential and was shared because the client gave explicit consent. "
           "Use it only to review this case.", "lock", "gold")

    tab_sum, tab_chat = st.tabs(["Case summary", "Conversation transcript"])
    with tab_sum:
        summary_grid(None)
    with tab_chat:
        render('<p class="aa-muted">The complete conversation transcript will be shown here.</p>')

    st.button("Back to referrals", icon=":material/arrow_back:", on_click=go,
              args=("advocate_referrals",), key="detail_back")
