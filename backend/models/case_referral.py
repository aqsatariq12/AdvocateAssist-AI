from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Index, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class CaseReferral(Base):
    """Table `case_referrals`: a case summary, the client's consent and the referral status.

    consent_status : pending | granted | declined
    referral_status: draft | awaiting_consent | ready_for_matching | matched | completed | cancelled
    (assigned_advocate_id, case_title, specialization come from migrations/001_referral_columns.sql)
    """

    __tablename__ = "case_referrals"
    __table_args__ = (
        CheckConstraint("consent_status IN ('pending','granted','declined')", name="case_referrals_consent_status_check"),
        CheckConstraint(
            "referral_status IN ('draft','awaiting_consent','ready_for_matching','matched','completed','cancelled')",
            name="case_referrals_referral_status_check",
        ),
        Index("idx_case_referrals_assigned_advocate", "assigned_advocate_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    chat_session_id: Mapped[str] = mapped_column(Uuid(as_uuid=False), ForeignKey("chat_sessions.id"), nullable=False)
    agno_session_id: Mapped[str] = mapped_column(String, nullable=False)
    case_summary: Mapped[str] = mapped_column(Text, nullable=False)
    consent_status: Mapped[str] = mapped_column(String, nullable=False, server_default="pending")
    consent_scope: Mapped[str | None] = mapped_column(String)
    consented_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    referral_status: Mapped[str] = mapped_column(String, nullable=False, server_default="draft")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    assigned_advocate_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    case_title: Mapped[str | None] = mapped_column(String(255))
    specialization: Mapped[str | None] = mapped_column(String(150))

    # relationships (two foreign keys point at users, so each one is named explicitly)
    user: Mapped["User"] = relationship(foreign_keys=[user_id])  # noqa: F821
    assigned_advocate: Mapped["User | None"] = relationship(foreign_keys=[assigned_advocate_id])  # noqa: F821
    chat_session: Mapped["ChatSession"] = relationship(back_populates="referrals")  # noqa: F821
