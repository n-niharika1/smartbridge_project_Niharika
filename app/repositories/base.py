"""Generic base repository providing common persistence operations."""
from __future__ import annotations

from typing import Generic, Type, TypeVar

from sqlalchemy.orm import Session

from app.database.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Reusable CRUD primitives shared by all concrete repositories."""

    model: Type[ModelT]

    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, instance: ModelT) -> ModelT:
        """Persist a new instance and refresh it with database-generated values."""
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def save(self, instance: ModelT) -> ModelT:
        """Commit pending changes to an already-tracked instance."""
        self.db.commit()
        self.db.refresh(instance)
        return instance

    def delete(self, instance: ModelT) -> None:
        """Delete an instance and commit the transaction."""
        self.db.delete(instance)
        self.db.commit()
