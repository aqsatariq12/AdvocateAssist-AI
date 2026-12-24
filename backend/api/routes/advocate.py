from fastapi import APIRouter

from backend.api.deps import DB, Advocate
from backend.schemas.case import ReferralDetail, ReferralListItem
from backend.services import referral_service

router = APIRouter(prefix="/advocate/referrals", tags=["Advocate"])


@router.get("", response_model=list[ReferralListItem])
def my_referrals(user: Advocate, db: DB):
    return referral_service.list_for_advocate(db, user)


@router.get("/{case_id}", response_model=ReferralDetail)
def referral(case_id: int, user: Advocate, db: DB):
    return referral_service.detail_for_advocate(db, user, case_id)
