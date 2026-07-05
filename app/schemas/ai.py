"""AI negotiation and history schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.schemas.common import ORMModel


class NegotiationStrategyOut(BaseModel):
    """AI-generated (or fallback) negotiation strategy."""

    source: str  # "gemini" | "fallback"
    strategy: str


class NegotiationEmailOut(BaseModel):
    """AI-generated (or fallback) lender-specific negotiation email/letter."""

    source: str  # "gemini" | "fallback"
    loan_id: int
    lender_name: str
    subject: str
    letter: str


class AIHistoryOut(ORMModel):
    """A persisted AI interaction record."""

    history_id: int
    user_id: int
    interaction_type: str
    negotiation_strategy: Optional[str]
    settlement_letter: Optional[str]
    ai_response: Optional[str]
    source: str
    generated_at: datetime
