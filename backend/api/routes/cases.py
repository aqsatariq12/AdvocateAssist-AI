from fastapi import APIRouter

from backend.api.deps import DB, Client
from backend.schemas.case import CaseOut, ConsentIn, ConsentOut, MatchOut, SummaryUpdateIn
from backend.services import matching_service, referral_service, summary_service

router = APIRouter(prefix="/cases", tags=["Cases and consent"])


@router.get("", response_model=list[CaseOut])
def list_cases(user: Client, db: DB):
    return [summary_service.to_case_out(c) for c in summary_service.list_cases(db, user)]


@router.get("/{case_id}", response_model=CaseOut)
def get_case(case_id: int, user: Client, db: DB):
    return summary_service.to_case_out(summary_service.get_case(db, user, case_id))


@router.put("/{case_id}/summary", response_model=CaseOut)
def update_summary(case_id: int, data: SummaryUpdateIn, user: Client, db: DB):
    return summary_service.to_case_out(summary_service.update_text(db, user, case_id, data.case_summary))


@router.post("/{case_id}/match", response_model=MatchOut)
def match(case_id: int, user: Client, db: DB):
    return matching_service.match_case(db, summary_service.get_case(db, user, case_id))


@router.post("/{case_id}/consent", response_model=ConsentOut)
def consent(case_id: int, data: ConsentIn, user: Client, db: DB):
    return referral_service.submit_decision(db, user, case_id, data.decision)


@router.post("/{case_id}/deliver", response_model=ConsentOut)
def deliver(case_id: int, user: Client, db: DB):
    """Retry sending. Refused unless consent was already granted."""
    return referral_service.deliver(db, user, case_id)
