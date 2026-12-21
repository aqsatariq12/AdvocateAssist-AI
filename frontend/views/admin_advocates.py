import streamlit as st

from components.cards import (empty_state, notice, page_header, preview_banner,
                              render, status_badge, table_header, VERIFICATION_BADGES)
from config import PREVIEW_MODE

COLUMNS = ["Full name", "Bar council", "License number", "Specialization", "Experience", "Status"]


def _list(empty_title, empty_text):
    table_header(COLUMNS)
    empty_state(empty_title, empty_text, "badge")


def render_page():
    page_header("Advocate Verification",
                "Check each advocate's credentials before they can receive case referrals.",
                eyebrow="Administration")
    if PREVIEW_MODE:
        preview_banner("The advocate list and the approve / reject actions are connected in a later phase.")

    notice("Only advocates with an <b>approved</b> verification status are matched to client referrals.",
           "shield")

    tab_p, tab_a, tab_r = st.tabs(["Pending review", "Approved", "Not approved"])
    with tab_p:
        _list("No advocates waiting", "New advocate registrations will appear here for review.")
    with tab_a:
        _list("No approved advocates yet", "Advocates you approve will be listed here.")
    with tab_r:
        _list("No rejected advocates", "Advocates that were not approved will be listed here.")

    render('<div class="aa-sectionlabel">Review panel</div>')
    with st.container(key="card_review"):
        render('<h3>Selected advocate</h3>')
        render('<p class="aa-card-text">Select an advocate from the list to review their details. '
               'Check the bar council and license number before approving.</p>')
        c1, c2, c3 = st.columns([1, 1, 3])
        c1.button("Approve", type="primary", disabled=True, use_container_width=True, key="adv_approve")
        c2.button("Reject", disabled=True, use_container_width=True, key="adv_reject")

    with st.expander("Status guide"):
        render(" ".join(status_badge("verification", k) for k in VERIFICATION_BADGES))
