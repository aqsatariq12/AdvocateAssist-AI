"""Reusable visual building blocks (cards, badges, empty states ...).

Everything here only DISPLAYS things. No database or agent calls.
"""
import html as _html

import streamlit as st

from components.icons import icon
from config import SUMMARY_SECTIONS


def render(markup: str):
    """Show an HTML snippet. Leading spaces are removed so Markdown
    does not mistake indented HTML for a code block."""
    flat = " ".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(flat, unsafe_allow_html=True)


def esc(value) -> str:
    return _html.escape("" if value is None else str(value))


# ---------- page header ----------
def page_header(title: str, subtitle: str = "", eyebrow: str = ""):
    eyebrow_html = f'<div class="aa-eyebrow">{esc(eyebrow)}</div>' if eyebrow else ""
    sub_html = f'<p class="aa-subtitle">{esc(subtitle)}</p>' if subtitle else ""
    render(f'<div class="aa-header">{eyebrow_html}<h1>{esc(title)}</h1>{sub_html}</div>')


# ---------- status badges ----------
# The values below are the REAL values used in case_summary_agent.py
CONSENT_BADGES = {
    "pending": ("Pending", "amber"),
    "granted": ("Granted", "green"),
    "declined": ("Declined", "red"),
}
REFERRAL_BADGES = {
    "draft": ("Draft", "grey"),
    "awaiting_consent": ("Awaiting consent", "amber"),
    "ready_for_matching": ("Ready for matching", "blue"),
    "matched": ("Sent to advocate", "green"),
    "completed": ("Completed", "green"),
    "cancelled": ("Cancelled", "red"),
}
VERIFICATION_BADGES = {
    "approved": ("Verified", "green"),
    "pending": ("Pending review", "amber"),
    "rejected": ("Not approved", "red"),
}


def badge(label: str, tone: str = "grey") -> str:
    return f'<span class="aa-badge aa-{tone}"><i></i>{esc(label)}</span>'


def status_badge(kind: str, value: str) -> str:
    table = {
        "consent": CONSENT_BADGES,
        "referral": REFERRAL_BADGES,
        "verification": VERIFICATION_BADGES,
    }[kind]
    label, tone = table.get(value, (str(value).replace("_", " ").title(), "grey"))
    return badge(label, tone)


# ---------- cards ----------
def stat_card(label: str, value: str, hint: str = "", icon_name: str = "file"):
    render(f"""
    <div class="aa-card aa-stat">
      <div class="aa-stat-icon">{icon(icon_name, 20)}</div>
      <div>
        <div class="aa-stat-label">{esc(label)}</div>
        <div class="aa-stat-value">{esc(value)}</div>
        <div class="aa-stat-hint">{esc(hint)}</div>
      </div>
    </div>""")


def card_title(title: str, text: str = "", icon_name: str = "file"):
    """Heading block used inside a bordered Streamlit container."""
    text_html = f'<p class="aa-card-text">{esc(text)}</p>' if text else ""
    render(f"""
    <div class="aa-card-head">
      <div class="aa-stat-icon">{icon(icon_name, 20)}</div>
      <div><h3>{esc(title)}</h3>{text_html}</div>
    </div>""")


def empty_state(title: str, text: str, icon_name: str = "folder"):
    render(f"""
    <div class="aa-empty">
      <div class="aa-empty-icon">{icon(icon_name, 28)}</div>
      <h4>{esc(title)}</h4>
      <p>{esc(text)}</p>
    </div>""")


def notice(text: str, icon_name: str = "shield", tone: str = "teal"):
    render(f"""
    <div class="aa-notice aa-notice-{tone}">
      <span>{icon(icon_name, 18)}</span><div>{text}</div>
    </div>""")


def preview_banner(text: str):
    render(f'<div class="aa-preview">{icon("eye", 16)}<span><b>Design preview.</b> {esc(text)}</span></div>')


def steps(items):
    """items = [(title, description), ...]"""
    cells = "".join(
        f'<div class="aa-step"><div class="aa-step-n">{i}</div>'
        f"<h4>{esc(t)}</h4><p>{esc(d)}</p></div>"
        for i, (t, d) in enumerate(items, start=1)
    )
    render(f'<div class="aa-steps">{cells}</div>')


def table_header(columns, weights=None):
    cells = "".join(f"<span>{esc(c)}</span>" for c in columns)
    weights = weights or [1] * len(columns)
    template = " ".join(f"{w}fr" for w in weights)
    render(f'<div class="aa-thead" style="grid-template-columns:{template}">{cells}</div>')


def fmt_date(value) -> str:
    try:
        return value.strftime("%d %b %Y")
    except AttributeError:
        return "—"


def clean_text(value: str) -> str:
    """Make the agent's markdown readable inside a simple card."""
    lines = []
    for line in (value or "").splitlines():
        stripped = line.strip()
        if stripped.startswith(("* ", "- ")):
            stripped = "• " + stripped[2:]
        lines.append(stripped.replace("**", ""))
    return "\n".join(lines).strip()


def field(label: str, value: str = ""):
    shown = esc(value) if value else '<span class="aa-muted">Not available</span>'
    render(f'<div class="aa-field"><label>{esc(label)}</label><div>{shown}</div></div>')


# ---------- case summary sections ----------
def summary_grid(data=None):
    """Show the 13 summary sections.

    data = None  -> placeholders ("not generated yet")
    data = dict  -> {section name: text}   (used from Phase 6 onwards)
    """
    blocks = []
    for name, icon_name in SUMMARY_SECTIONS:
        text = (data or {}).get(name)
        body = (
            f'<div class="aa-section-body">{esc(clean_text(text))}</div>'
            if text
            else '<div class="aa-section-body aa-muted">Will appear after the summary is generated.</div>'
        )
        wide = " aa-wide" if name in {"Problem Description", "Key Facts", "Original Incident"} else ""
        blocks.append(
            f'<div class="aa-section{wide}"><div class="aa-section-title">'
            f'<span>{icon(icon_name, 16)}</span>{esc(name)}</div>{body}</div>'
        )
    render(f'<div class="aa-section-grid">{"".join(blocks)}</div>')
