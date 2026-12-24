from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base


class ReferralRecipient(Base):
    __tablename__ = "referral_recipients"

    referral_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("case_referrals.id"), primary_key=True)
    advocate_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), primary_key=True)
    sent_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())