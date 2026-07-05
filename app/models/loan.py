"""Loans entity — loan information, repayment details and borrower liabilities."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.settlement_record import SettlementRecord
    from app.models.user import User


class Loan(Base):
    """A borrower loan account.

    Includes the ER-diagram attributes plus fields the financial/settlement
    engines require (``lender_name``, ``emi``, ``overdue_months``).
    """

    __tablename__ = "loans"

    loan_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"), index=True, nullable=False
    )
    lender_name: Mapped[str] = mapped_column(String(150), nullable=False)
    loan_type: Mapped[str] = mapped_column(String(80), nullable=False)
    loan_amount: Mapped[float] = mapped_column(Float, nullable=False)
    outstanding_amount: Mapped[float] = mapped_column(Float, nullable=False)
    interest_rate: Mapped[float] = mapped_column(Float, nullable=False)
    emi: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    overdue_months: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    due_date: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="loans")
    settlements: Mapped[List["SettlementRecord"]] = relationship(
        back_populates="loan", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Loan loan_id={self.loan_id} lender={self.lender_name!r}>"
