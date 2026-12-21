import streamlit as st

from components.cards import (badge, notice, page_header, preview_banner,
                              render, summary_grid)
from config import PREVIEW_MODE
from state import go


def render_page():
    page_header("Case Summary",
                "A structured summary of your conversation for a lawyer to review.",
                eyebrow="Case")

    if PREVIEW_MODE:
        preview_banner("Summary generation is connected in Phase 6.")

    a, b, c = st.columns([1.2, 1.2, 3])
    a.button("Generate summary", type="primary", icon=":material/auto_awesome:",
             disabled=True, use_container_width=True, key="gen_summary")
    b.button("Regenerate", icon=":material/refresh:", disabled=True,
             use_container_width=True, key="regen_summary")
    c.markdown(badge("No summary yet", "grey"), unsafe_allow_html=True)

    tab_view, tab_edit = st.tabs(["Summary", "Review and edit"])

    with tab_view:
        summary_grid(None)

    with tab_edit:
        notice("Edits change only the <b>summary text</b>. Your original conversation "
               "transcript is stored separately and is never altered by editing.", "lock")
        st.text_area("Summary text", value="", height=220, disabled=True,
                     placeholder="The generated summary will appear here for review.",
                     label_visibility="collapsed")
        st.button("Save edits", disabled=True, key="save_edits")

    render('<div style="height:1rem"></div>')
    st.button("Continue to consent", type="primary", icon=":material/arrow_forward:",
              disabled=True, key="to_consent")
    st.caption("Available after you have generated and reviewed a summary.")

    if PREVIEW_MODE:
        st.button("Preview the consent screen", on_click=go, args=("consent",), key="prev_consent")
