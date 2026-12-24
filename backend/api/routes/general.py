from fastapi import APIRouter
from sqlalchemy import inspect, text

from backend.api.deps import DB, CurrentUser
from backend.core.database import engine
from backend.core.errors import ServiceUnavailable
from backend.services import auth_service, matching_service

router = APIRouter(tags=["General"])
NEEDED = {"assigned_advocate_id", "case_title", "specialization"}


@router.get("/health")
def health():
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        cols = {c["name"] for c in inspect(engine).get_columns("case_referrals")}
    except Exception:
        raise ServiceUnavailable("Cannot connect to the database. Check PostgreSQL and DB_URL.")
    if NEEDED - cols:
        raise ServiceUnavailable("The case_referrals table is missing columns: " + ", ".join(sorted(NEEDED - cols)))
    return {"status": "ok"}


@router.get("/specializations/known", response_model=list[str])
def known(db: DB):
    return auth_service.known_specializations(db)


@router.get("/specializations/available", response_model=list[str])
def available(user: CurrentUser, db: DB):
    return matching_service.available_specializations(db)
