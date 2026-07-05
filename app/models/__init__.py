"""ORM models package.

Importing every model here ensures they are registered on ``Base.metadata`` so
that ``Base.metadata.create_all()`` creates all tables.
"""
from app.models.ai_history import AIHistory
from app.models.financial_profile import FinancialProfile
from app.models.loan import Loan
from app.models.settlement_record import SettlementRecord
from app.models.user import User

__all__ = [
    "User",
    "FinancialProfile",
    "Loan",
    "SettlementRecord",
    "AIHistory",
]
