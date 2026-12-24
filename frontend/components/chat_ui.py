"""Chat interface pieces. Display only: no agent calls in Phase 2."""
import streamlit as st

from components.cards import render, esc
from components.icons import icon
from state import ask

SUGGESTED_QUESTIONS = [
    "What are my fundamental rights under the Constitution?",
    "What should I do if I am arrested without a warrant?",
    "Does the Constitution protect my right to a fair trial?",
    "What does the Constitution say about property rights?",
]

USER_AVATAR = ":material/person:"
ASSISTANT_AVATAR = ":material/balance:"


def welcome_panel():
    render(f"""
    <div class="aa-welcome">
      <div class="aa-welcome-mark">{icon("scale", 30)}</div>
      <h2>How can I help you today?</h2>
      <p>Ask about your rights under the Constitution of Pakistan.
      I explain legal information in simple language. I do not give legal advice.</p>
    </div>""")


def suggestion_chips():
    cols = st.columns(2)
    for i, question in enumerate(SUGGESTED_QUESTIONS):
        with cols[i % 2]:
            st.button(question, key=f"suggest_{i}", use_container_width=True,
                      on_click=ask, args=(question,))


def message(role: str, content: str):
    """One chat bubble. role = 'user' or 'assistant'."""
    avatar = USER_AVATAR if role == "user" else ASSISTANT_AVATAR
    with st.chat_message(role, avatar=avatar):
        st.markdown(content)


def typing_indicator():
    render('<div class="aa-typing"><span></span><span></span><span></span>'
           '<em>Advocate Assistant is thinking</em></div>')


def conversation_item(title: str, subtitle: str = "", active: bool = False):
    cls = "aa-convo aa-convo-active" if active else "aa-convo"
    sub = f"<small>{esc(subtitle)}</small>" if subtitle else ""
    render(f'<div class="{cls}"><b>{esc(title)}</b>{sub}</div>')
