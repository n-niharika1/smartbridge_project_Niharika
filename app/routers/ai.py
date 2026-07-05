"""AI negotiation endpoints: strategy, letter generation and history."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai import negotiation_service
from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.repositories.ai_history_repo import AIHistoryRepository
from app.schemas.ai import AIHistoryOut, NegotiationEmailOut, NegotiationStrategyOut

router = APIRouter(tags=["ai"])


@router.get("/ai-negotiation-strategy", response_model=NegotiationStrategyOut)
def ai_negotiation_strategy(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NegotiationStrategyOut:
    """Generate an AI (or fallback) debt-negotiation strategy and record it."""
    return negotiation_service.generate_strategy(db, current_user)


@router.get(
    "/generate-negotiation-email/{loan_id}", response_model=NegotiationEmailOut
)
def generate_negotiation_email(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> NegotiationEmailOut:
    """Generate a lender-specific settlement-request letter for one loan."""
    return negotiation_service.generate_email(db, current_user, loan_id)


@router.get("/ai-history", response_model=List[AIHistoryOut])
def ai_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[AIHistoryOut]:
    """Return the borrower's past AI interactions, newest first."""
    records = AIHistoryRepository(db).list_for_user(current_user.user_id)
    return [AIHistoryOut.model_validate(record) for record in records]
