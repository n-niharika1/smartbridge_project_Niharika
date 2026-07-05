"""Settlement prediction schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMModel


class SettlementResult(BaseModel):
    """A single loan's computed settlement recommendation."""

    loan_id: int
    lender_name: str
    outstanding_amount: float
    interest_rate: float
    emi: float
    suggested_settlement_percentage: float
    recommended_amount: float
    risk_score: int
    risk_category: str


class SettlementRecordOut(ORMModel):
    """A persisted settlement record."""

    settlement_id: int
    user_id: int
    loan_id: int
    settlement_prediction: str
    recommended_amount: float
    suggested_settlement_percentage: float
    risk_score: int
    risk_category: str
    priority_level: str
    created_at: datetime
