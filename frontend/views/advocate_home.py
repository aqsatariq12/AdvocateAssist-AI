import streamlit as st

from components.cards import (card_title, empty_state, esc, fmt_date, notice, render,
                              stat_card, status_badge)
from components.errors import friendly_errors
from services import auth_service, referral_service
from state import go, open_case


def pending_notice():
    render('<div class="aa-pending-box"><b>Your profile is awaiting verification.</b><br>'
           'An administrator must approve your profile before you can receive case referrals.</div>')


def render_page():
    user = st.session_state.user
    approved = auth_service.is_advocate_approved(user["id"])
    status = (user.get("profile") or {}).get("verification_status") or "pending"

    render(f"""
    <div class="aa-hero">
      <div class="aa-eyebrow">ADVOCATE DASHBOARD</div>
      <h2>Welcome, {esc(user['name'])}</h2>
      <p>Review case referrals that clients have explicitly agreed to share with you.</p>
    </div>""")
    if not approved:
        pending_notice()

    referrals = []
    if approved:
        with friendly_errors():
            referrals = referral_service.list_for_advocate(user["id"])

    s1, s2 = st.columns(2, gap="large")
    with s1:
        stat_card("Referrals received", str(len(referrals)), "Shared with your consent", "inbox")
    with s2:
        with st.container(key="card_verif"):
            card_title("Profile verification", "Only verified advocates receive referrals.", "badge")
            render(status_badge("verification", status))

    render('<div class="aa-sectionlabel">Recent assigned cases</div>')
    if not referrals:
        empty_state("No referrals yet", "Cases shared with you after client consent will appear here.", "inbox")
    for r in referrals[:5]:
        with st.container(key=f"row_home_{r['id']}"):
            c = st.columns([3, 2, 1.2], vertical_alignment="center")
            c[0].markdown(f"**{r['title']}**")
            c[1].write(f"{r['specialization'] or '—'} · {fmt_date(r['received_at'])}")
            c[2].button("Open", key=f"home_open_{r['id']}", on_click=open_case,
                        args=(r["id"], "referral_detail"), use_container_width=True)
    st.button("Open all referrals", type="primary", on_click=go, args=("advocate_referrals",),
              key="adv_open_ref")
