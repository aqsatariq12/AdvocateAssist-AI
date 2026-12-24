import streamlit as st

from components.cards import (empty_state, esc, notice, page_header, render, status_badge)
from components.errors import friendly_errors
from components.icons import icon
from services import referral_service, summary_service
from state import go


def _share_card(title, text, icon_name, extra_class=""):
    render(f"""
    <div class="aa-share {extra_class}">
      <div class="aa-stat-icon">{icon(icon_name, 20)}</div>
      <div><h4>{title}</h4><p>{text}</p></div>
    </div>""")


def _decide(user_id, ref_id, decision):
    try:
        with st.spinner("Saving your decision..." if decision == "declined" else "Saving consent and sending..."):
            st.session_state.consent_result = referral_service.submit_decision(
                user_id, ref_id, decision)
    except Exception as err:
        from services.errors import ServiceError
        if isinstance(err, ServiceError):
            st.error(str(err))
            return
        import logging
        logging.getLogger("advocate_assistant").exception("Consent failed")
        st.error("Something went wrong. Nothing was shared. Please try again.")
        return
    st.rerun()


def _match(user_id, ref) -> dict | None:
    """The matching agent chooses the specialization. It is asked once per summary text."""
    cache = st.session_state.setdefault("match_cache", {})
    key = (ref["id"], hash(ref["case_summary"]))
    if key in cache:
        return cache[key]
    if ref.get("specialization"):      # already chosen earlier: no new AI call needed
        spec = ref["specialization"]
        cache[key] = {"specialization": spec, "reason": None,
                      "available": spec in referral_service.available_specializations()}
        return cache[key]
    with friendly_errors("The case could not be analysed right now."):
        with st.spinner("Finding the right legal specialization for your case..."):
            cache[key] = referral_service.match_case(user_id, ref["id"])
        return cache[key]
    return None


def _match_box(match):
    """Shows what the agent chose. The client cannot change it."""
    if match is None:
        if st.button("Try again", key="match_retry"):
            st.rerun()
        return False
    spec, reason = match["specialization"], match.get("reason")
    if not spec:
        st.warning("We could not match your case to any advocate specialization that is available "
                   "on the platform right now, so it cannot be shared yet.")
        return False
    render(f'<div class="aa-cell" style="margin-bottom:.8rem"><small>Matched legal area</small>'
           f'<b>{esc(spec)}</b>'
           f'{f"<small>{esc(reason)}</small>" if reason else ""}</div>')
    if not match["available"]:
        st.warning("No verified advocate is available for this specialization right now.")
        return False
    return True


def _result_box(ref, result, user_id):
    if result["consent"] == "declined":
        notice("You declined. <b>Nothing was shared or sent.</b>", "lock", "gold")
    elif result["sent"]:
        notice("Thank you. Your consent was recorded and your case was sent to matching verified advocates.", "shield")
    else:
        notice(f"Your consent was recorded, but the case could not be sent yet: {esc(result['error'])}",
               "alert", "gold")
        if st.button("Retry sending", type="primary", key="consent_retry"):
            with st.spinner("Sending..."):
                st.session_state.consent_result = referral_service.deliver_referral(user_id, ref["id"])
            st.rerun()


def render_page():
    user = st.session_state.user
    page_header("Consent and Referral", "Please read what will be shared before you decide.",
                eyebrow="Your privacy")

    ref = None
    with friendly_errors():
        if st.session_state.case_ref:
            ref = summary_service.get_referral(user["id"], st.session_state.case_ref)
    if ref is None:
        empty_state("No case selected", "Open a case summary first, then continue to consent.", "file")
        st.button("Go to Case Summary", type="primary", on_click=go, args=("case_summary",), key="cons_none")
        return

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        render(f'<div class="aa-card" style="margin-bottom:1rem"><div class="aa-cell"><b>{esc(ref["title"])}</b>'
               f'<small>{esc(ref["category"] or "")}</small></div></div>')
        render('<div class="aa-sectionlabel" style="margin-top:0">What will be shared</div>')
        _share_card("AI-generated case summary",
                    "The structured summary and legal category you reviewed on the previous screen.", "file")
        _share_card("Complete conversation transcript",
                    "Your full, original conversation with the AI assistant, sent as a PDF attachment.", "chat")
        render('<div class="aa-sectionlabel">What will not be shared</div>')
        _share_card("Your other conversations and cases",
                    "Only this one conversation and its summary are included.", "folder", "aa-noshare")
        _share_card("Your password or account credentials",
                    "These are never included in a referral.", "lock", "aa-noshare")

    with right:
        with st.container(key="card_consent"):
            render(f'<div class="aa-card-head"><div class="aa-stat-icon">{icon("shield", 20)}</div>'
                   '<div><h3>Your decision</h3></div></div>')
            result = st.session_state.consent_result
            if ref["consent_status"] != "pending":
                render(f'{status_badge("consent", ref["consent_status"])} {status_badge("referral", ref["referral_status"])}')
                if result:
                    _result_box(ref, result, user["id"])
                else:
                    render('<p class="aa-card-text" style="margin-top:.8rem">A decision has already been '
                           'recorded for this case.</p>')
            else:
                render('<p class="aa-card-text" style="margin-bottom:1rem">Our assistant reads your case and '
                       'chooses the legal specialization. The referral is then sent by email to up to five verified. '
                       'advocate in that area. Nothing is shared unless you agree.</p>')
                can_share = _match_box(_match(user["id"], ref))
                agreed = st.checkbox(
                    "I understand and consent to sharing my AI-generated case summary and "
                    "my complete original conversation transcript with up to five matching verified advocates",
                    key=f"consent_checkbox_{ref['id']}")
                if st.button("Agree and continue", type="primary", disabled=not (agreed and can_share),
                             use_container_width=True, key="consent_agree"):
                    _decide(user["id"], ref["id"], "granted")
                if st.button("Decline", use_container_width=True, key="consent_decline"):
                    _decide(user["id"], ref["id"], "declined")

    st.button("Back to case summary", icon=":material/arrow_back:", on_click=go,
              args=("case_summary",), key="consent_back")
