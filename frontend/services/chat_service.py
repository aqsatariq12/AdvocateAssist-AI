"""Conversations, through the API."""
import requests

from services import api
from services.errors import ServiceError


def list_conversations(user_id: int, limit: int = 50) -> list:
    return api.call("GET", "/chats", params={"limit": limit})


def create_conversation(user_id: int, first_message: str) -> str:
    return api.call("POST", "/chats", json={"first_message": first_message})["id"]


def get_messages(user_id: int, chat_id) -> list:
    return api.call("GET", f"/chats/{chat_id}/messages")


def stream_reply(user_id: int, chat_id, user_text: str):
    response = api.send("POST", f"/chats/{chat_id}/messages", json={"message": user_text},
                        stream=True, timeout=180)
    response.encoding = "utf-8"
    try:
        yield from response.iter_content(chunk_size=None, decode_unicode=True)
    except requests.RequestException:
        raise ServiceError("The answer was interrupted. Please try again.")


def discard_if_empty(user_id: int, chat_id) -> None:
    try:
        api.call("DELETE", f"/chats/{chat_id}/if-empty")
    except ServiceError:
        pass

def delete_conversation(user_id: int, chat_id) -> None:
    api.call("DELETE", f"/chats/{chat_id}")