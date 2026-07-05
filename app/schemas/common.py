"""Shared/base schema utilities."""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Base schema for models read directly from SQLAlchemy ORM objects."""

    model_config = ConfigDict(from_attributes=True)


class Message(BaseModel):
    """Generic message envelope for simple responses."""

    detail: str
