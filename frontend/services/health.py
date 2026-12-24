"""Startup check: is the API (and its database) ready?"""
from services import api
from services.errors import ServiceError


def check_database() -> str | None:
    try:
        api.call("GET", "/health")
    except ServiceError as err:
        return str(err)
    return None
