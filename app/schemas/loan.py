"""Loan schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class LoanIn(BaseModel):
    """Payload to create a loan."""

    lender_name: str = Field(..., min_length=1, max_length=150)
    loan_type: str = Field(..., min_length=1, max_length=80)
    loan_amount: float = Field(..., gt=0)
    outstanding_amount: float = Field(..., ge=0)
    interest_rate: float = Field(..., ge=0, le=100)
    emi: float = Field(default=0.0, ge=0)
    overdue_months: int = Field(default=0, ge=0)
    due_date: Optional[str] = Field(default=None, max_length=40)


class LoanOut(ORMModel):
    """Loan response."""

    loan_id: int
    user_id: int
    lender_name: str
    loan_type: str
    loan_amount: float
    outstanding_amount: float
    interest_rate: float
    emi: float
    overdue_months: int
    due_date: Optional[str]
    created_at: datetime
