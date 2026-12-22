from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class ChatSession(Base):
    """Table `chat_sessions`: one row per conversation.

    `agno_session_id` links the row to the conversation stored by Agno (table advocate_sessions).
    """

    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(Uuid(as_uuid=False), primary_key=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str | None] = mapped_column(String(200), server_default="New chat")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    agno_session_id: Mapped[str | None] = mapped_column(String)

    user: Mapped["User"] = relationship(back_populates="chat_sessions")  # noqa: F821
    referrals: Mapped[list["CaseReferral"]] = relationship(back_populates="chat_session")  # noqa: F821
