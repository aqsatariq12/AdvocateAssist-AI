"""Show friendly errors instead of crashing the page."""
import logging
from contextlib import contextmanager

import streamlit as st

from services.errors import ServiceError

log = logging.getLogger("advocate_assistant")


@contextmanager
def friendly_errors(default: str = "Something went wrong. Please try again."):
    try:
        yield
    except ServiceError as err:
        st.error(str(err))
    except Exception:
        log.exception("Unexpected error")
        st.error(f"{default} (technical details are in the terminal)")
