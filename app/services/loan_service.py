"""Loan and financial-profile service.

Handles loan creation/listing/deletion (with ownership enforcement) and
create-or-update of the borrower's financial profile, including a deterministic
financial-health score derived from the borrower's surplus capacity.
"""
from __future__ import annotations

from typing import List

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.core.logging import get_logger
from app.models.financial_profile import FinancialProfile
from app.models.loan import Loan
from app.models.user import User
from app.repositories.financial_profile_repo import FinancialProfileRepository
from app.repositories.loan_repo import LoanRepository
from app.schemas.financial import ProfileIn
from app.schemas.loan import LoanIn

logger = get_logger(__name__)


def add_loan(db: Session, user: User, data: LoanIn) -> Loan:
    """Create and persist a new loan for the given borrower.

    Args:
        db: Active database session.
        user: The authenticated borrower who will own the loan.
        data: Validated loan payload.

    Returns:
        The newly created :class:`Loan`.
    """
    repo = LoanRepository(db)
    loan = repo.create(
        user_id=user.user_id,
        lender_name=data.lender_name,
        loan_type=data.loan_type,
        loan_amount=data.loan_amount,
        outstanding_amount=data.outstanding_amount,
        interest_rate=data.interest_rate,
        emi=data.emi,
        overdue_months=data.overdue_months,
        due_date=data.due_date,
    )
    logger.info("Added loan loan_id=%s for user_id=%s", loan.loan_id, user.user_id)
    return loan


def list_loans(db: Session, user: User) -> List[Loan]:
    """Return all loans owned by the borrower, newest first."""
    return LoanRepository(db).list_for_user(user.user_id)


def delete_loan(db: Session, user: User, loan_id: int) -> None:
    """Delete a loan owned by the borrower.

    Args:
        db: Active database session.
        user: The authenticated borrower.
        loan_id: The id of the loan to delete.

    Raises:
        NotFoundError: If the loan does not exist or is not owned by the user.
    """
    repo = LoanRepository(db)
    loan = repo.get_for_user(user.user_id, loan_id)
    if loan is None:
        raise NotFoundError("Loan not found.")

    repo.delete(loan)
    logger.info("Deleted loan loan_id=%s for user_id=%s", loan_id, user.user_id)


def _financial_health_score(
    monthly_income: float, monthly_expenses: float, existing_debts: float
) -> float:
    """Compute a 0-100 financial-health score from surplus capacity.

    The score is the share of monthly income remaining after expenses and a
    conservative 5%-of-existing-debt monthly servicing allowance, clamped to
    the 0-100 range. Higher means healthier.
    """
    if monthly_income <= 0:
        return 0.0

    debt_servicing = existing_debts * 0.05
    surplus = monthly_income - monthly_expenses - debt_servicing
    score = (surplus / monthly_income) * 100
    return round(max(0.0, min(100.0, score)), 2)


def update_profile(db: Session, user: User, data: ProfileIn) -> FinancialProfile:
    """Create or update the borrower's financial profile.

    Recomputes and stores the financial-health score on every update.

    Args:
        db: Active database session.
        user: The authenticated borrower.
        data: Validated profile payload.

    Returns:
        The persisted :class:`FinancialProfile`.
    """
    score = _financial_health_score(
        data.monthly_income, data.monthly_expenses, data.existing_debts
    )

    profile = FinancialProfileRepository(db).upsert(
        user_id=user.user_id,
        monthly_income=data.monthly_income,
        monthly_expenses=data.monthly_expenses,
        existing_debts=data.existing_debts,
        lump_sum_available=data.lump_sum_available,
        financial_health_score=score,
    )
    logger.info("Updated financial profile for user_id=%s (score=%s)", user.user_id, score)
    return profile
