"""The ONLY place where the frontend makes HTTP calls to the FastAPI server."""
import os
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

from services.errors import ServiceError

load_dotenv(Path(__file__).resolve().parents[2] / ".env")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")


def _dates(value):
    """JSON sends dates as text; the pages expect datetime objects."""
    if isinstance(value, list):
        return [_dates(v) for v in value]
    if isinstance(value, dict):
        return {k: datetime.fromisoformat(v.replace("Z", "+00:00"))
                if k.endswith("_at") and isinstance(v, str) else _dates(v)
                for k, v in value.items()}
    return value


def send(method: str, path: str, timeout: int = 30, stream: bool = False, **kwargs):
    token = st.session_state.get("api_token")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        response = requests.request(method, API_URL + path, headers=headers,
                                    timeout=timeout, stream=stream, **kwargs)
    except requests.RequestException:
        raise ServiceError("Cannot reach the API server. Is uvicorn running?", 503)
    if not response.ok:
        try:
            detail = response.json()["detail"]
        except Exception:
            detail = "The server had a problem. Please try again."
        raise ServiceError(str(detail), response.status_code)
    return response


def call(method: str, path: str, **kwargs):
    response = send(method, path, **kwargs)
    return None if response.status_code == 204 else _dates(response.json())
