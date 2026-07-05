"""Immutable context objects describing a borrower's situation for AI prompts.

These dataclasses give the prompt builders and the rule-based fallback engine a
single, well-typed view of the borrower and their loans, decoupled from the ORM
models and Pydantic schemas.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class LoanContext:
    """A single loan enriched with its computed settlement recommendation."""

    loan_id: int
    lender_name: str
    loan_type: str
    outstanding_amount: float
    interest_rate: float
    emi: float
    overdue_months: int
    settlement_percentage: float
    recommended_amount: float
    risk_category: str


@dataclass(frozen=True)
class BorrowerContext:
    """A borrower's overall financial snapshot plus their loan portfolio."""

    name: str
    monthly_income: float
    monthly_expenses: float
    surplus: float
    emi_ratio_percent: float
    debt_to_income_percent: float
    stress_level: str
    total_outstanding: float
    lump_sum_available: float = 0.0
    loans: List[LoanContext] = field(default_factory=list)
