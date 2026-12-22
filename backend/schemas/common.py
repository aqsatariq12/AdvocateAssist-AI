from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageOut(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class Detail(BaseModel):
    detail: str


__all__ = ["ORMModel", "MessageOut", "Detail", "datetime"]
