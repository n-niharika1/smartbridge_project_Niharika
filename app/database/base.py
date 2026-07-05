"""SQLAlchemy declarative base shared by every ORM model."""
from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Declarative base class; all ORM models inherit from this."""

    pass
