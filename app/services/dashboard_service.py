"""Dashboard aggregation service.

Composes the outputs of the financial engine and settlement engine into the
single payload the borrower dashboard needs, so the frontend can render the full
overview from one request.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.financial_profile_repo import FinancialProfileRepository
from app.repositories.loan_repo import LoanRepository
from app.schemas.auth import UserOut
from app.schemas.dashboard import DashboardOut
from app.schemas.financial import ProfileOut
from app.schemas.loan import LoanOut
from app.services.financial_engine import (
    calculate_financial_health,
    calculate_loan_priority,
)
from app.services.settlement_service import predict_settlements


def build_dashboard(db: Session, user: User) -> DashboardOut:
    """Assemble the aggregated dashboard payload for a borrower.

    Args:
        db: Active database session.
        user: The authenticated borrower.

    Returns:
        A :class:`DashboardOut` bundling the user, financial-health metrics,
        loans, per-loan priorities and settlement recommendations.
    """
    loans = LoanRepository(db).list_for_user(user.user_id)
    profile = FinancialProfileRepository(db).get_by_user(user.user_id)

    health = calculate_financial_health(user, loans)
    priorities = calculate_loan_priority(loans, health.emi_ratio_percent)
    settlements = predict_settlements(user, loans, health.emi_ratio_percent)

    return DashboardOut(
        user=UserOut.model_validate(user),
        profile=ProfileOut.model_validate(profile) if profile else None,
        financial_health=health,
        loans=[LoanOut.model_validate(loan) for loan in loans],
        loan_priorities=priorities,
        settlements=settlements,
    )
