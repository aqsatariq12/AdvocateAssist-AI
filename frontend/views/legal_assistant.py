import streamlit as st

from components import chat_ui
from components.cards import fmt_date, page_header, render
from components.errors import friendly_errors
from services import chat_service
from services.errors import ServiceError
from state import new_chat, open_chat


def _send(user_id: int, chat_id, prompt: str):
    """Send one message and stream the answer. Returns the chat id."""
    is_new = chat_id is None
    chat_ui.message("user", prompt)
    try:
        if is_new:
            chat_id = chat_service.create_conversation(user_id, prompt)
            st.session_state.active_chat = chat_id
        with st.chat_message("assistant", avatar=chat_ui.ASSISTANT_AVATAR):
            holder = st.empty()
            with holder.container():
                chat_ui.typing_indicator()

            def pieces():
                first = True
                for piece in chat_service.stream_reply(user_id, chat_id, prompt):
                    if first:
                        holder.empty()
                        first = False
                    yield piece

            st.write_stream(pieces())
    except ServiceError as err:
        st.session_state.chat_error = str(err)
        if is_new and chat_id:
            chat_service.discard_if_empty(user_id, chat_id)
            st.session_state.active_chat = None
    except Exception:
        import logging
        logging.getLogger("advocate_assistant").exception("Chat failed")
        st.session_state.chat_error = ("The assistant could not answer right now. "
                                       "Please check that Ollama and your Gemini key are working, then try again.")
        if is_new and chat_id:
            chat_service.discard_if_empty(user_id, chat_id)
            st.session_state.active_chat = None
    st.rerun()


def _conversation_row(user_id: int, conv: dict):
    """One saved chat with its delete button."""
    active = conv["id"] == st.session_state.active_chat
    left, right = st.columns([4, 1])
    left.button(conv["title"], key=f"conv_{conv['id']}", use_container_width=True,
                type="primary" if active else "secondary",
                help=fmt_date(conv["created_at"]), on_click=open_chat, args=(conv["id"],))

    if not conv["can_delete"]:
        right.button("", icon=":material/delete:", key=f"del_{conv['id']}", disabled=True,
                     help="Sent to an advocate, so it cannot be deleted")
        return

    with right.popover("", icon=":material/delete:"):
        st.write("Delete permanently? Any unsent case summary is deleted too.")
        if st.button("Yes, delete", key=f"yes_{conv['id']}"):
            try:
                chat_service.delete_conversation(user_id, conv["id"])
                if active:
                    st.session_state.active_chat = None
            except ServiceError as err:
                st.session_state.chat_error = str(err)
            st.rerun()


def render_page():
    user = st.session_state.user
    page_header("AI Legal Assistant",
                "General legal information based on the Constitution of Pakistan.", eyebrow="Assistant")

    if st.session_state.chat_error:
        st.error(st.session_state.chat_error)
        st.session_state.chat_error = None

    prompt = st.chat_input("Ask a legal question")
    if not prompt and st.session_state.pending_prompt:
        prompt, st.session_state.pending_prompt = st.session_state.pending_prompt, None

    side, main = st.columns([1, 3], gap="large")

    with side:
        with st.container(key="card_convos"):
            st.button("New conversation", icon=":material/add:", type="primary",
                      use_container_width=True, on_click=new_chat, key="new_chat")
            render('<div class="aa-sectionlabel" style="font-size:1rem;margin:1.2rem 0 .6rem">'
                   'Previous conversations</div>')
            convs = []
            with friendly_errors():
                convs = chat_service.list_conversations(user["id"])
            if not convs:
                render('<p class="aa-muted" style="font-size:.86rem">No conversations yet. '
                       'Your saved chats will be listed here.</p>')
            for c in convs:
                _conversation_row(user["id"], c)

    with main:
        chat_id = st.session_state.active_chat
        messages = []
        if chat_id:
            try:
                messages = chat_service.get_messages(user["id"], chat_id)
            except ServiceError:
                st.session_state.active_chat = chat_id = None

        if not messages and not prompt:
            chat_ui.welcome_panel()
            chat_ui.suggestion_chips()
        for m in messages:
            chat_ui.message(m["role"], m["content"])
        if prompt:
            _send(user["id"], chat_id, prompt)

        render('<p class="aa-muted" style="text-align:center;font-size:.8rem;margin-top:1.2rem">'
               'This assistant gives general legal information, not legal advice.</p>')