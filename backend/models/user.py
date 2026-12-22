from datetime import datetime

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, String, false, func, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class User(Base):
    """Table `users`.

    role: 'user' = client, 'lawyer' = advocate, 'admin' = administrator.
    Column types, lengths, defaults and nullability match the real PostgreSQL table.
    """

    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('admin','user','lawyer')", name="users_role_check"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, server_default="user")
    is_active: Mapped[bool | None] = mapped_column(Boolean, server_default=true())
    is_verified: Mapped[bool | None] = mapped_column(Boolean, server_default=false())
    # NOTE: in your database these two are "timestamp WITHOUT time zone"
    created_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    lawyer_profile: Mapped["LawyerProfile | None"] = relationship(  # noqa: F821
        back_populates="user", uselist=False, lazy="joined"
    )
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user")  # noqa: F821
