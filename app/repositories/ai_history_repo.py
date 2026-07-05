"""AI history repository."""
from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select

from app.models.ai_history import AIHistory
from app.repositories.base import BaseRepository


class AIHistoryRepository(BaseRepository[AIHistory]):
    """Data-access operations for :class:`AIHistory`."""

    model = AIHistory

    def list_for_user(self, user_id: int) -> List[AIHistory]:
        """Return the user's AI interaction history, newest first."""
        stmt = (
            select(AIHistory)
            .where(AIHistory.user_id == user_id)
            .order_by(AIHistory.history_id.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def create(
        self,
        *,
        user_id: int,
        interaction_type: str,
        source: str,
        negotiation_strategy: Optional[str] = None,
        settlement_letter: Optional[str] = None,
        ai_response: Optional[str] = None,
    ) -> AIHistory:
        """Persist a new AI interaction record."""
        record = AIHistory(
            user_id=user_id,
            interaction_type=interaction_type,
            source=source,
            negotiation_strategy=negotiation_strategy,
            settlement_letter=settlement_letter,
            ai_response=ai_response,
        )
        return self.add(record)
