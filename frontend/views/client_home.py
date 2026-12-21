import streamlit as st

from components.cards import (card_title, empty_state, page_header, preview_banner,
                              render, steps, stat_card, esc)
from config import PREVIEW_MODE
from state import go


def render_page():
    name = (st.session_state.user or {}).get("name")
    greeting = f"Welcome back, {esc(name)}" if name else "Welcome to Advocate Assistant"

    if PREVIEW_MODE:
        preview_banner("Screens show empty states. Real data arrives in later phases.")

    render(f"""
    <div class="aa-hero">
      <div class="aa-eyebrow">CLIENT DASHBOARD</div>
      <h2>{greeting}</h2>
      <p>Ask questions about your rights, review a clear summary of your situation,
      and decide whether to share it with a verified advocate.</p>
    </div>""")

    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(key="card_start"):
            card_title("Start a legal conversation",
                       "Ask the AI assistant about your rights under the Constitution of Pakistan.", "chat")
            st.button("Open Legal Assistant", type="primary", on_click=go,
                      args=("legal_assistant",), key="home_start")
    with c2:
        with st.container(key="card_cases"):
            card_title("My cases",
                       "Review your case summaries and see whether they have been shared.", "folder")
            st.button("View my cases", on_click=go, args=("my_cases",), key="home_cases")

    s1, s2, s3 = st.columns(3, gap="large")
    with s1:
        stat_card("Conversations", "—", "Connected in Phase 5", "chat")
    with s2:
        stat_card("Case summaries", "—", "Connected in Phase 6", "file")
    with s3:
        stat_card("Shared with advocates", "—", "Connected in Phase 7", "shield")

    render('<div class="aa-sectionlabel">Recent activity</div>')
    empty_state("No activity yet",
                "Your conversations and case updates will appear here once you start using the assistant.",
                "clock")

    render('<div class="aa-sectionlabel">How it works</div>')
    steps([
        ("Ask", "Chat with the AI assistant about your legal situation."),
        ("Review", "Generate a structured case summary and check it carefully."),
        ("Consent", "Decide whether to share your summary and full conversation."),
        ("Referral", "A verified advocate with a matching specialization receives your case."),
    ])
