"""Users entity — represents borrowers registered on the FinRelief AI platform."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, String, func
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.ai_history import AIHistory
    from app.models.financial_profile import FinancialProfile
    from app.models.loan import Loan
    from app.models.settlement_record import SettlementRecord


class User(Base):
    """A borrower account.

    A user owns exactly one financial profile (1:1) and may own many loans,
    settlement records and AI-history entries (1:M each).
    """

    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)  # bcrypt hash
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    profile: Mapped[Optional["FinancialProfile"]] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    loans: Mapped[List["Loan"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    settlements: Mapped[List["SettlementRecord"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )
    ai_history: Mapped[List["AIHistory"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    # ---- Convenience proxies so the financial engine can read `user.monthly_income`
    #      while income/expenses remain normalized in the Financial_Profiles table. ----
    @hybrid_property
    def monthly_income(self) -> float:
        """Borrower monthly income, sourced from the linked financial profile."""
        return float(self.profile.monthly_income) if self.profile else 0.0

    @hybrid_property
    def monthly_expenses(self) -> float:
        """Borrower monthly expenses, sourced from the linked financial profile."""
        return float(self.profile.monthly_expenses) if self.profile else 0.0

    @hybrid_property
    def lump_sum_available(self) -> float:
        """One-time cash available for settlement, from the financial profile."""
        return float(self.profile.lump_sum_available) if self.profile else 0.0

    def __repr__(self) -> str:  # pragma: no cover
        return f"<User user_id={self.user_id} email={self.email!r}>"
