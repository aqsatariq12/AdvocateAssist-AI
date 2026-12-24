import streamlit as st

from components.cards import (VERIFICATION_BADGES, empty_state, esc, notice, page_header,
                              render, status_badge)
from components.errors import friendly_errors
from services import admin_service


def _list(admin_id, status, empty_title, empty_text):
    rows = []
    with friendly_errors():
        rows = admin_service.list_advocates(admin_id, status)
    if not rows:
        empty_state(empty_title, empty_text, "badge")
    for r in rows:
        with st.container(key=f"row_adv_{status}_{r['user_id']}"):
            c = st.columns([3.2, 2.2, 1.6, 1.6], vertical_alignment="center")
            c[0].markdown(f"**{r['full_name']}**  \n{r['email']}")
            c[1].markdown(f"{r['specialization'] or '—'}  \n{r['bar_council'] or '—'} · "
                          f"License {r['license_number'] or '—'} · {r['experience_years'] or 0} yrs")
            if status != "approved":
                if c[2].button("Approve", type="primary", key=f"ap_{status}_{r['user_id']}",
                               use_container_width=True):
                    with friendly_errors():
                        admin_service.set_verification(admin_id, r["user_id"], "approved")
                        st.rerun()
            else:
                c[2].markdown(status_badge("verification", "approved"), unsafe_allow_html=True)
            if status == "pending":
                if c[3].button("Reject", key=f"rj_{r['user_id']}", use_container_width=True):
                    with friendly_errors():
                        admin_service.set_verification(admin_id, r["user_id"], "rejected")
                        st.rerun()
            elif status == "approved":
                if c[3].button("Revoke", key=f"rv_{r['user_id']}", use_container_width=True):
                    with friendly_errors():
                        admin_service.set_verification(admin_id, r["user_id"], "rejected")
                        st.rerun()
            else:
                c[3].write("")


def render_page():
    admin_id = st.session_state.user["id"]
    page_header("Advocate Verification",
                "Check each advocate's credentials before they can receive case referrals.",
                eyebrow="Administration")
    notice("Only advocates with an <b>approved</b> verification status are matched to client referrals. "
           "Check the bar council and license number before approving.", "shield")

    tab_p, tab_a, tab_r = st.tabs(["Pending review", "Approved", "Not approved"])
    with tab_p:
        _list(admin_id, "pending", "No advocates waiting", "New advocate registrations will appear here for review.")
    with tab_a:
        _list(admin_id, "approved", "No approved advocates yet", "Advocates you approve will be listed here.")
    with tab_r:
        _list(admin_id, "rejected", "No rejected advocates", "Advocates that were not approved will be listed here.")

    with st.expander("Status guide"):
        render(" ".join(status_badge("verification", k) for k in VERIFICATION_BADGES))
