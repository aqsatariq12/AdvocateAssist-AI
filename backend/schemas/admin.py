from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class StatsOut(BaseModel):
    users: int
    pending_advocates: int
    referrals: int
    matched: int


class AdvocateAdminOut(BaseModel):
    user_id: int
    full_name: str
    email: str
    bar_council: str | None
    license_number: str | None
    specialization: str | None
    experience_years: int | None
    verification_status: str


class VerificationIn(BaseModel):
    decision: Literal["approved", "rejected"]


class UserAdminOut(BaseModel):
    id: int
    username: str
    email: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime | None


class ActiveIn(BaseModel):
    active: bool


class ReferralAdminOut(BaseModel):
    """STATUS INFORMATION ONLY - no summary text and no transcript."""
    id: int
    user_id: int
    specialization: str | None
    consent_status: str
    referral_status: str
    created_at: datetime
