"""Financial-analysis endpoints: health, debt timeline and dashboard aggregate."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.repositories.loan_repo import LoanRepository
from app.schemas.dashboard import DashboardOut
from app.schemas.financial import DebtTimelineOut, FinancialHealthOut
from app.services import dashboard_service
from app.services.financial_engine import (
    calculate_financial_health,
    simulate_debt_timeline,
)

router = APIRouter(tags=["financial"])


@router.get("/financial-health", response_model=FinancialHealthOut)
def financial_health(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FinancialHealthOut:
    """Return the borrower's computed financial-health metrics."""
    loans = LoanRepository(db).list_for_user(current_user.user_id)
    return calculate_financial_health(current_user, loans)


@router.get("/debt-timeline", response_model=DebtTimelineOut)
def debt_timeline(
    extra_payment: float = Query(
        default=0.0, ge=0, description="Optional extra monthly payment."
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DebtTimelineOut:
    """Simulate the borrower's month-by-month debt-repayment timeline."""
    loans = LoanRepository(db).list_for_user(current_user.user_id)
    return simulate_debt_timeline(current_user, loans, extra_payment)


@router.get("/dashboard-data", response_model=DashboardOut)
def dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardOut:
    """Return the aggregated dashboard payload for the borrower."""
    return dashboard_service.build_dashboard(db, current_user)
