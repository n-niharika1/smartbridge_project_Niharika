"""AI_History entity — AI-generated negotiation strategies, letters and responses."""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:  # pragma: no cover
    from app.models.user import User


class AIHistory(Base):
    """A single AI interaction record for a borrower."""

    __tablename__ = "ai_history"

    history_id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"), index=True, nullable=False
    )
    interaction_type: Mapped[str] = mapped_column(String(50), default="strategy", nullable=False)
    negotiation_strategy: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    settlement_letter: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    source: Mapped[str] = mapped_column(String(20), default="fallback", nullable=False)  # gemini|fallback
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="ai_history")

    def __repr__(self) -> str:  # pragma: no cover
        return f"<AIHistory history_id={self.history_id} type={self.interaction_type!r}>"
