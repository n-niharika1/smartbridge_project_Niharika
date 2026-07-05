"""User repository."""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Data-access operations for :class:`User`."""

    model = User

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Return the user with the given id, or ``None``."""
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        """Return the user with the given email (case-sensitive), or ``None``."""
        stmt = select(User).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def create(self, *, name: str, email: str, hashed_password: str) -> User:
        """Create and persist a new user."""
        user = User(name=name, email=email, password=hashed_password)
        return self.add(user)
