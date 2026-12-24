import streamlit as st

from components.cards import (empty_state, esc, notice, page_header, render, status_badge,
                              summary_grid)
from components.errors import friendly_errors
from services import chat_service, referral_service, summary_service
from services.errors import ServiceError
from state import go, open_case


def _generate(user_id, chat_id):
    try:
        with st.spinner("Preparing your case summary. This can take a little while..."):
            rid = summary_service.generate_summary(user_id, chat_id)
    except ServiceError as err:
        st.error(str(err))
        return
    except Exception:
        import logging
        logging.getLogger("advocate_assistant").exception("Summary failed")
        st.error("The summary could not be generated. Please try again in a moment.")
        return
    st.session_state.case_ref = rid
    st.rerun()


def _choose_conversation(user_id):
    """No case selected: pick a conversation, then show its latest case (if any)."""
    convs = chat_service.list_conversations(user_id)
    if not convs:
        empty_state("No conversations yet",
                    "Talk to the AI assistant first. A summary is created from your conversation.", "chat")
        st.button("Start a conversation", type="primary", on_click=go,
                  args=("legal_assistant",), key="sum_start")
        return None, None
    labels = {c["id"]: c["title"] for c in convs}
    ids = list(labels)
    default = ids.index(st.session_state.active_chat) if st.session_state.active_chat in ids else 0
    chat_id = st.selectbox("Conversation", ids, index=default, format_func=lambda i: labels[i],
                           key="summary_chat_select")
    return chat_id, summary_service.latest_for_chat(user_id, chat_id)


def render_page():
    user = st.session_state.user
    page_header("Case Summary", "A structured summary of your conversation for a lawyer to review.",
                eyebrow="Case")

    ref, chat_id = None, None
    with friendly_errors():
        if st.session_state.case_ref:
            try:
                ref = summary_service.get_referral(user["id"], st.session_state.case_ref)
                chat_id = ref["chat_session_id"]
            except ServiceError:
                st.session_state.case_ref = None
        if ref is None:
            chat_id, ref = _choose_conversation(user["id"])
            if chat_id is None:
                return

    if ref is None:
        if chat_id:
            notice("No summary has been created for this conversation yet. "
                   "The summary is created from <b>your own messages</b> and can be reviewed before anything is shared.",
                   "file")
            if st.button("Generate summary", type="primary", icon=":material/auto_awesome:", key="gen_summary"):
                _generate(user["id"], chat_id)
        return

    pending = ref["consent_status"] == "pending"
    render(f"""<div style="display:flex;gap:.6rem;flex-wrap:wrap;align-items:center;margin-bottom:1rem">
               <b>{esc(ref['title'])}</b>
               {status_badge('consent', ref['consent_status'])} {status_badge('referral', ref['referral_status'])}
               </div>""")

    tab_view, tab_edit = st.tabs(["Summary", "Review and edit"])
    with tab_view:
        summary_grid(summary_service.parse_summary(ref["case_summary"]) or None)
        if not summary_service.parse_summary(ref["case_summary"]):
            st.markdown(ref["case_summary"])
    with tab_edit:
        if pending:
            notice("Edits change only the <b>summary text</b>. Your original conversation "
                   "transcript is stored separately and is never altered by editing.", "lock")
            edited = st.text_area("Summary text", value=ref["case_summary"], height=360,
                                  label_visibility="collapsed", key=f"edit_{ref['id']}")
            if st.button("Save edits", key="save_edits"):
                with friendly_errors():
                    summary_service.update_summary_text(user["id"], ref["id"], edited)
                    st.success("Your edits were saved.")
                    st.rerun()
        else:
            notice("This summary can no longer be edited because a consent decision has been recorded.",
                   "lock", "gold")

    render('<div style="height:.6rem"></div>')
    if pending:
        a, b, c = st.columns([1.3, 1.3, 2])
        if a.button("Continue to consent", type="primary", icon=":material/arrow_forward:", key="to_consent"):
            open_case(ref["id"], "consent")
            st.rerun()
        if b.button("Regenerate", icon=":material/refresh:", key="regen_summary"):
            _generate(user["id"], ref["chat_session_id"])
        c.caption("Regenerating replaces the current summary text, including any edits.")
    elif ref["consent_status"] == "granted" and ref["referral_status"] == "ready_for_matching":
        notice("Your consent is saved, but the case has not been sent yet.", "alert", "gold")
        if st.button("Retry sending to advocate", type="primary", key="retry_send"):
            with st.spinner("Sending..."):
                result = referral_service.deliver_referral(user["id"], ref["id"])
            if result["sent"]:
                st.success("The case was sent to a verified advocate.")
                st.rerun()
            else:
                st.error(result["error"])
    elif ref["referral_status"] == "matched":
        notice("This case was sent to a verified advocate with your consent.", "shield")
    elif ref["consent_status"] == "declined":
        notice("You declined to share this case. Nothing was sent. "
               "To ask for help with the same issue, generate a new summary from the conversation.", "lock", "gold")

    if st.session_state.case_ref:
        st.button("Back to My Cases", icon=":material/arrow_back:", on_click=go, args=("my_cases",),
                  key="sum_back")
