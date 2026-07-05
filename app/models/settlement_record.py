"""Settlement_Records entity — settlement predictions and recommendations."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.loan import Loan
    from app.models.user import User


class SettlementRecord(Base):
    """A persisted settlement prediction for a specific loan of a borrower."""

    __tablename__ = "settlement_records"

    settlement_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"), index=True, nullable=False
    )
    loan_id: Mapped[int] = mapped_column(
        ForeignKey("loans.loan_id", ondelete="CASCADE"), index=True, nullable=False
    )
    settlement_prediction: Mapped[str] = mapped_column(String(255), nullable=False)
    recommended_amount: Mapped[float] = mapped_column(Float, nullable=False)
    suggested_settlement_percentage: Mapped[float] = mapped_column(Float, nullable=False)
    risk_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    risk_category: Mapped[str] = mapped_column(String(20), nullable=False)
    priority_level: Mapped[str] = mapped_column(String(20), default="Low", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="settlements")
    loan: Mapped["Loan"] = relationship(back_populates="settlements")

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"<SettlementRecord settlement_id={self.settlement_id} "
            f"loan_id={self.loan_id} pct={self.suggested_settlement_percentage}>"
        )
