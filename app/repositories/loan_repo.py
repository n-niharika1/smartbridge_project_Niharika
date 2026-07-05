"""Loan repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select

from app.models.loan import Loan
from app.repositories.base import BaseRepository


class LoanRepository(BaseRepository[Loan]):
    """Data-access operations for :class:`Loan`."""

    model = Loan

    def get_by_id(self, loan_id: int) -> Optional[Loan]:
        """Return the loan with the given id, or ``None``."""
        return self.db.get(Loan, loan_id)

    def get_for_user(self, user_id: int, loan_id: int) -> Optional[Loan]:
        """Return a loan only if it belongs to the given user (ownership check)."""
        stmt = select(Loan).where(Loan.loan_id == loan_id, Loan.user_id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def list_for_user(self, user_id: int) -> List[Loan]:
        """Return all loans owned by the user, newest first."""
        stmt = select(Loan).where(Loan.user_id == user_id).order_by(Loan.loan_id.desc())
        return list(self.db.execute(stmt).scalars().all())

    def create(self, *, user_id: int, **fields) -> Loan:
        """Create and persist a new loan for the user."""
        loan = Loan(user_id=user_id, **fields)
        return self.add(loan)
