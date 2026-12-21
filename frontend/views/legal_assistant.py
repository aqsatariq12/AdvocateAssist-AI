import streamlit as st

from components import chat_ui
from components.cards import page_header, preview_banner, render
from config import PREVIEW_MODE


def render_page():
    page_header("AI Legal Assistant",
                "General legal information based on the Constitution of Pakistan.",
                eyebrow="Assistant")

    if PREVIEW_MODE:
        preview_banner("The chat box is switched off. The assistant is connected in Phase 4.")

    side, main = st.columns([1, 3], gap="large")

    with side:
        with st.container(key="card_convos"):
            st.button("New conversation", icon=":material/add:", type="primary",
                      use_container_width=True, disabled=True, key="new_chat")
            render('<div class="aa-sectionlabel" style="font-size:1rem;margin:1.2rem 0 .6rem">Previous conversations</div>')
            render('<p class="aa-muted" style="font-size:.86rem">No conversations yet. '
                   'Your saved chats will be listed here.</p>')

    with main:
        chat_ui.welcome_panel()
        chat_ui.suggestion_chips(disabled=True)

        if PREVIEW_MODE:
            with st.expander("Preview of message styles (sample text, not real data)"):
                chat_ui.message("user", "Sample question: what are my rights if I am detained?")
                chat_ui.message("assistant", "Sample reply: this shows how assistant answers will look.")
                chat_ui.typing_indicator()

        render('<p class="aa-muted" style="text-align:center;font-size:.8rem;margin-top:1.2rem">'
               'This assistant gives general legal information, not legal advice.</p>')

    st.chat_input("Ask a legal question (available in Phase 4)", disabled=True)
