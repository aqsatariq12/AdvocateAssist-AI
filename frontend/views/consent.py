import streamlit as st

from components.cards import page_header, preview_banner, render
from components.icons import icon
from config import PREVIEW_MODE
from state import go


def _share_card(title, text, icon_name, extra_class=""):
    render(f"""
    <div class="aa-share {extra_class}">
      <div class="aa-stat-icon">{icon(icon_name, 20)}</div>
      <div><h4>{title}</h4><p>{text}</p></div>
    </div>""")


def render_page():
    page_header("Consent and Referral",
                "Please read what will be shared before you decide.",
                eyebrow="Your privacy")

    if PREVIEW_MODE:
        preview_banner("Nothing is saved or sent from this screen yet. It is connected in Phase 7.")

    left, right = st.columns([1.5, 1], gap="large")

    with left:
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
            render('<p class="aa-card-text" style="margin-bottom:1rem">The referral is sent by email to a '
                   'verified advocate whose specialization matches your case. '
                   'Nothing is shared unless you agree.</p>')
            agreed = st.checkbox(
                "I understand and consent to sharing my AI-generated case summary and "
                "my complete original conversation transcript with an authorized advocate.",
                key="consent_checkbox")
            clicked_agree = st.button("Agree and continue", type="primary", disabled=not agreed,
                                      use_container_width=True, key="consent_agree")
            clicked_decline = st.button("Decline", use_container_width=True, key="consent_decline")

            if clicked_agree:
                st.info("Preview only: nothing was saved or sent.")
            if clicked_decline:
                st.info("Preview only: nothing was saved. When connected, declining sends nothing.")

    st.button("Back to case summary", icon=":material/arrow_back:", on_click=go,
              args=("case_summary",), key="consent_back")
