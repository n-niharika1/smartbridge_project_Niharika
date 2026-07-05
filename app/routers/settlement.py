"""Settlement prediction endpoint (requires authentication)."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.repositories.loan_repo import LoanRepository
from app.schemas.settlement import SettlementResult
from app.services.financial_engine import calculate_financial_health
from app.services.settlement_service import store_settlements

router = APIRouter(tags=["settlement"])


@router.get("/settlement-predictor", response_model=List[SettlementResult])
def settlement_predictor(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SettlementResult]:
    """Compute, persist and return per-loan settlement recommendations."""
    loans = LoanRepository(db).list_for_user(current_user.user_id)
    health = calculate_financial_health(current_user, loans)
    return store_settlements(db, current_user, loans, health.emi_ratio_percent)
