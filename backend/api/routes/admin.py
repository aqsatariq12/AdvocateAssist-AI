from typing import Literal

from fastapi import APIRouter

from backend.api.deps import DB, Admin
from backend.schemas.admin import (ActiveIn, AdvocateAdminOut, ReferralAdminOut, StatsOut,
                                   UserAdminOut, VerificationIn)
from backend.services import admin_service

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats", response_model=StatsOut)
def stats(admin: Admin, db: DB):
    return admin_service.stats(db)


@router.get("/advocates", response_model=list[AdvocateAdminOut])
def advocates(admin: Admin, db: DB, status: Literal["pending", "approved", "rejected"] = "pending"):
    return admin_service.list_advocates(db, status)


@router.patch("/advocates/{user_id}/verification", status_code=204)
def verify(user_id: int, data: VerificationIn, admin: Admin, db: DB):
    admin_service.set_verification(db, user_id, data.decision)


@router.get("/users", response_model=list[UserAdminOut])
def users(admin: Admin, db: DB, search: str = "", role: str = "all", active: str = "all"):
    return admin_service.list_users(db, search, role, active)


@router.patch("/users/{user_id}/active", status_code=204)
def set_active(user_id: int, data: ActiveIn, admin: Admin, db: DB):
    admin_service.set_active(db, admin, user_id, data.active)


@router.get("/referrals", response_model=list[ReferralAdminOut])
def referrals(admin: Admin, db: DB):
    return admin_service.list_referrals(db)
