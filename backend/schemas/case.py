from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from backend.schemas.common import MessageOut


class CaseListItem(BaseModel):
    id: int
    chat_session_id: str
    title: str
    category: str
    specialization: str | None
    consent_status: str
    referral_status: str
    created_at: datetime
    updated_at: datetime
    consented_at: datetime | None = None


class CaseOut(CaseListItem):
    case_summary: str
    sections: dict[str, str]


class SummaryUpdateIn(BaseModel):
    case_summary: str = Field(min_length=1, max_length=20000)


class MatchOut(BaseModel):
    specialization: str | None
    reason: str | None = None
    available: bool           # True when a verified advocate exists for this specialization


class ConsentIn(BaseModel):
    decision: Literal["granted", "declined"]


class ConsentOut(BaseModel):
    consent: str
    sent: bool
    error: str | None = None


class ReferralListItem(BaseModel):
    id: int
    title: str
    specialization: str | None
    referral_status: str
    received_at: datetime


class ReferralDetail(ReferralListItem):
    case_summary: str
    sections: dict[str, str]
    transcript: list[MessageOut]
