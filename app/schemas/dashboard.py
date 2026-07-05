"""Aggregated dashboard schema."""
from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel

from app.schemas.auth import UserOut
from app.schemas.financial import FinancialHealthOut, LoanPriorityItem, ProfileOut
from app.schemas.loan import LoanOut
from app.schemas.settlement import SettlementResult


class DashboardOut(BaseModel):
    """Everything the borrower dashboard needs in a single response."""

    user: UserOut
    profile: Optional[ProfileOut]
    financial_health: FinancialHealthOut
    loans: List[LoanOut]
    loan_priorities: List[LoanPriorityItem]
    settlements: List[SettlementResult]
