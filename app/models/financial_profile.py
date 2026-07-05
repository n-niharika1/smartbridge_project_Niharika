"""Financial_Profiles entity — borrower financial information for settlement analysis."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.user import User


class FinancialProfile(Base):
    """One-to-one financial profile for a borrower."""

    __tablename__ = "financial_profiles"

    profile_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"),
        unique=True,
        index=True,
        nullable=False,
    )
    monthly_income: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    monthly_expenses: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    existing_debts: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    # One-time cash a borrower can put toward a settlement (SRS: "Lump Sum Available").
    lump_sum_available: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    financial_health_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    user: Mapped["User"] = relationship(back_populates="profile")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<FinancialProfile profile_id={self.profile_id} user_id={self.user_id}>"
