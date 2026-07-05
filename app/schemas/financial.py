"""Financial profile and financial-health schemas."""
from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class ProfileIn(BaseModel):
    """Payload to create/update a borrower's financial profile."""

    monthly_income: float = Field(..., ge=0)
    monthly_expenses: float = Field(..., ge=0)
    existing_debts: float = Field(default=0.0, ge=0)
    lump_sum_available: float = Field(default=0.0, ge=0)


class ProfileOut(ORMModel):
    """Financial profile response."""

    profile_id: int
    user_id: int
    monthly_income: float
    monthly_expenses: float
    existing_debts: float
    lump_sum_available: float
    financial_health_score: float


class FinancialHealthOut(BaseModel):
    """Computed financial-health metrics (mirrors the SRS financial engine)."""

    total_emi: float
    total_outstanding: float
    surplus: float
    emi_ratio_percent: float
    debt_to_income_percent: float
    stress_level: str
    total_loans: int


class LoanPriorityItem(BaseModel):
    """A single loan enriched with its computed priority."""

    loan_id: int
    lender_name: str
    outstanding_amount: float
    interest_rate: float
    overdue_months: int
    emi: float
    priority: str


class TimelinePoint(BaseModel):
    """A single month in the debt-repayment simulation."""

    month: int
    remaining_balance: float


class DebtTimelineOut(BaseModel):
    """Result of the debt-repayment timeline simulation."""

    months_to_debt_free: int
    final_remaining_balance: float
    timeline_preview: List[TimelinePoint]
