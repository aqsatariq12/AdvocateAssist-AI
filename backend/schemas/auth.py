import re
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class LawyerProfileOut(BaseModel):
    full_name: str
    bar_council: str | None = None
    license_number: str | None = None
    specialization: str | None = None
    experience_years: int | None = None
    verification_status: str | None = None


class UserOut(BaseModel):
    id: int
    email: str
    username: str
    name: str                                   # what the UI shows
    role: Literal["client", "advocate", "admin"]  # UI role (DB: user / lawyer / admin)
    is_active: bool
    is_verified: bool
    advocate_approved: bool = False
    created_at: datetime | None = None
    profile: LawyerProfileOut | None = None


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


def _clean_email(value: str) -> str:
    value = (value or "").strip().lower()
    if not _EMAIL_RE.match(value):
        raise ValueError("Please enter a valid email address.")
    return value


class ClientRegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: str
    password: str
    password_confirm: str

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 2:
            raise ValueError("Please enter your full name.")
        return v

    @field_validator("email")
    @classmethod
    def _email(cls, v: str) -> str:
        return _clean_email(v)

    @field_validator("password")
    @classmethod
    def _password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters.")
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password is too long (maximum 72 characters).")
        return v

    @model_validator(mode="after")
    def _match(self):
        if self.password != self.password_confirm:
            raise ValueError("The two passwords do not match.")
        return self


class AdvocateRegisterIn(ClientRegisterIn):
    bar_council: str = Field(min_length=2, max_length=150)
    license_number: str = Field(min_length=2, max_length=100)
    specialization: str = Field(min_length=2, max_length=150)
    experience_years: int = Field(default=0, ge=0, le=70)


class ProfileUpdateIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)


class LoginIn(BaseModel):
    email: str
    password: str
