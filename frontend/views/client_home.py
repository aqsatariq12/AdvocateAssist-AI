import streamlit as st

from components.cards import (badge, card_title, empty_state, esc, fmt_date, render,
                              status_badge, steps, stat_card)
from components.errors import friendly_errors
from services import chat_service, summary_service
from state import go


def render_page():
    user = st.session_state.user
    convs, cases = [], []
    with friendly_errors():
        convs = chat_service.list_conversations(user["id"])
        cases = summary_service.list_cases(user["id"])

    render(f"""
    <div class="aa-hero">
      <div class="aa-eyebrow">CLIENT DASHBOARD</div>
      <h2>Welcome back, {esc(user['name'])}</h2>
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

    shared = sum(1 for c in cases if c["referral_status"] in ("matched", "completed"))
    s1, s2, s3 = st.columns(3, gap="large")
    with s1:
        stat_card("Conversations", str(len(convs)), "Saved chats", "chat")
    with s2:
        stat_card("Case summaries", str(len(cases)), "Generated so far", "file")
    with s3:
        stat_card("Shared with advocates", str(shared), "With your consent", "shield")

    render('<div class="aa-sectionlabel">Recent activity</div>')
    items = [(c["created_at"], "Conversation", c["title"], "") for c in convs[:5]]
    items += [(c["created_at"], "Case", c["title"], status_badge("referral", c["referral_status"]))
              for c in cases[:5]]
    items.sort(key=lambda x: x[0], reverse=True)
    if not items:
        empty_state("No activity yet",
                    "Your conversations and case updates will appear here once you start using the assistant.",
                    "clock")
    for when, kind, title, status in items[:5]:
        render(f"""<div class="aa-card" style="margin-bottom:.6rem;display:flex;justify-content:space-between;
                   align-items:center;gap:1rem"><div class="aa-cell"><b>{esc(title)}</b>
                   <small>{kind} · {fmt_date(when)}</small></div><div>{status}</div></div>""")

    render('<div class="aa-sectionlabel">How it works</div>')
    steps([
        ("Ask", "Chat with the AI assistant about your legal situation."),
        ("Review", "Generate a structured case summary and check it carefully."),
        ("Consent", "Decide whether to share your summary and full conversation."),
        ("Referral", "A verified advocate with a matching specialization receives your case."),
    ])
