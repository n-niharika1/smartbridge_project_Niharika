"""Settlement record repository."""
from __future__ import annotations

from typing import List

from sqlalchemy import delete, select

from app.models.settlement_record import SettlementRecord
from app.repositories.base import BaseRepository


class SettlementRepository(BaseRepository[SettlementRecord]):
    """Data-access operations for :class:`SettlementRecord`."""

    model = SettlementRecord

    def list_for_user(self, user_id: int) -> List[SettlementRecord]:
        """Return all settlement records for the user, newest first."""
        stmt = (
            select(SettlementRecord)
            .where(SettlementRecord.user_id == user_id)
            .order_by(SettlementRecord.settlement_id.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def delete_for_user(self, user_id: int) -> None:
        """Remove existing settlement records for the user (recomputed each run)."""
        self.db.execute(
            delete(SettlementRecord).where(SettlementRecord.user_id == user_id)
        )
        self.db.commit()

    def bulk_create(self, records: List[SettlementRecord]) -> List[SettlementRecord]:
        """Persist multiple settlement records in a single transaction."""
        self.db.add_all(records)
        self.db.commit()
        return records
