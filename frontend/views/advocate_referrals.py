import streamlit as st

from components.cards import empty_state, page_header, preview_banner, table_header
from config import PREVIEW_MODE
from state import go

COLUMNS = ["Referral ID", "Case title", "Specialization", "Date received", "Status", ""]


def render_page():
    page_header("Case Referrals", "Cases that clients have agreed to share with you.", eyebrow="Referrals")
    if PREVIEW_MODE:
        preview_banner("Real referrals are connected in Phase 8.")

    table_header(COLUMNS)
    empty_state("No referrals yet",
                "Only referrals that a client has authorized and that are assigned to you are shown here.",
                "inbox")
    if PREVIEW_MODE:
        st.button("Preview the referral details screen", on_click=go,
                  args=("referral_detail",), key="prev_ref_detail")
