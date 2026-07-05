"""Financial profile repository."""
from __future__ import annotations

from typing import Optional

from sqlalchemy import select

from app.models.financial_profile import FinancialProfile
from app.repositories.base import BaseRepository


class FinancialProfileRepository(BaseRepository[FinancialProfile]):
    """Data-access operations for :class:`FinancialProfile`."""

    model = FinancialProfile

    def get_by_user(self, user_id: int) -> Optional[FinancialProfile]:
        """Return the user's financial profile, or ``None`` if not yet created."""
        stmt = select(FinancialProfile).where(FinancialProfile.user_id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def upsert(
        self,
        *,
        user_id: int,
        monthly_income: float,
        monthly_expenses: float,
        existing_debts: float,
        lump_sum_available: float,
        financial_health_score: float,
    ) -> FinancialProfile:
        """Create the profile if absent, otherwise update it in place."""
        profile = self.get_by_user(user_id)
        if profile is None:
            profile = FinancialProfile(
                user_id=user_id,
                monthly_income=monthly_income,
                monthly_expenses=monthly_expenses,
                existing_debts=existing_debts,
                lump_sum_available=lump_sum_available,
                financial_health_score=financial_health_score,
            )
            return self.add(profile)

        profile.monthly_income = monthly_income
        profile.monthly_expenses = monthly_expenses
        profile.existing_debts = existing_debts
        profile.lump_sum_available = lump_sum_available
        profile.financial_health_score = financial_health_score
        return self.save(profile)
