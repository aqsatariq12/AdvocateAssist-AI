from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class LawyerProfile(Base):
    """Table `lawyer_profiles` (one row per advocate). verification_status: pending | approved | rejected."""

    __tablename__ = "lawyer_profiles"
    __table_args__ = (
        CheckConstraint(
            "verification_status IN ('pending','approved','rejected')",
            name="lawyer_profiles_verification_status_check",
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    bar_council: Mapped[str | None] = mapped_column(String(150))
    license_number: Mapped[str | None] = mapped_column(String(100), unique=True)
    specialization: Mapped[str | None] = mapped_column(String(255))
    experience_years: Mapped[int | None] = mapped_column(Integer, server_default="0")
    verification_status: Mapped[str | None] = mapped_column(String(20), server_default="pending")
    created_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    user: Mapped["User"] = relationship(back_populates="lawyer_profile")  # noqa: F821
