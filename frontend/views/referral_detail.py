import streamlit as st

from components import chat_ui
from components.cards import empty_state, esc, fmt_date, notice, render, status_badge, summary_grid
from components.errors import friendly_errors
from services import auth_service, referral_service, summary_service
from state import go


def render_page():
    user = st.session_state.user
    from components.cards import page_header
    page_header("Referral Details", "Case information shared with you by the client.", eyebrow="Referral")

    ref = None
    if auth_service.is_advocate_approved(user["id"]) and st.session_state.case_ref:
        with friendly_errors():
            ref = referral_service.get_for_advocate(user["id"], st.session_state.case_ref)
    if ref is None:
        empty_state("Referral not available",
                    "Open a referral from your list. Only cases shared with you are shown.", "inbox")
        st.button("Back to referrals", on_click=go, args=("advocate_referrals",), key="detail_none")
        return

    notice("This information is confidential and was shared because the client gave explicit consent. "
           "Use it only to review this case.", "lock", "gold")
    render(f"""<div style="display:flex;gap:.6rem;flex-wrap:wrap;align-items:center;margin-bottom:1rem">
               <b>Referral #{ref['id']} · {esc(ref['title'])}</b>
               {status_badge('referral', ref['referral_status'])}
               <span class="aa-muted" style="font-size:.85rem">Received {fmt_date(ref['received_at'])}</span></div>""")

    tab_sum, tab_chat = st.tabs(["Case summary", "Conversation transcript"])
    with tab_sum:
        parsed = summary_service.parse_summary(ref["case_summary"])
        summary_grid(parsed or None)
        if not parsed:
            st.markdown(ref["case_summary"])
    with tab_chat:
        messages = ref["transcript"]      # only what the client and the assistant said
        if not messages:
            st.info("No conversation text is available for this referral.")
        for m in messages:
            role = "user" if m["role"] == "user" else "assistant"
            chat_ui.message(role, m["content"] or "(no text)")

    st.button("Back to referrals", icon=":material/arrow_back:", on_click=go,
              args=("advocate_referrals",), key="detail_back")
