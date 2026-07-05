"""System endpoints: root banner and database connectivity check."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import get_db

router = APIRouter(tags=["system"])


@router.get("/")
def read_root() -> dict[str, str]:
    """Return a simple service banner (used as a liveness check)."""
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "status": "running",
        "version": settings.API_VERSION,
    }


@router.get("/test-db")
def test_db(db: Session = Depends(get_db)) -> dict[str, str]:
    """Verify database connectivity by issuing a trivial query."""
    db.execute(text("SELECT 1"))
    return {"database_status": "Connected"}
