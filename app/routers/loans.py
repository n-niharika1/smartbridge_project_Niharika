"""Loan and financial-profile endpoints (all require authentication)."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import Message
from app.schemas.financial import ProfileIn, ProfileOut
from app.schemas.loan import LoanIn, LoanOut
from app.services import loan_service

router = APIRouter(tags=["loans"])


@router.put("/update-profile", response_model=ProfileOut)
def update_profile(
    data: ProfileIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ProfileOut:
    """Create or update the borrower's financial profile."""
    profile = loan_service.update_profile(db, current_user, data)
    return ProfileOut.model_validate(profile)


@router.post("/add-loan", response_model=LoanOut, status_code=status.HTTP_201_CREATED)
def add_loan(
    data: LoanIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> LoanOut:
    """Add a new loan to the borrower's portfolio."""
    loan = loan_service.add_loan(db, current_user, data)
    return LoanOut.model_validate(loan)


@router.get("/loans", response_model=List[LoanOut])
def list_loans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[LoanOut]:
    """List all loans owned by the borrower."""
    loans = loan_service.list_loans(db, current_user)
    return [LoanOut.model_validate(loan) for loan in loans]


@router.delete("/delete-loan/{loan_id}", response_model=Message)
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Message:
    """Delete a loan owned by the borrower."""
    loan_service.delete_loan(db, current_user, loan_id)
    return Message(detail="Loan deleted successfully.")
