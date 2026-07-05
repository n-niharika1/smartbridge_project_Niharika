"""Shared pytest fixtures.

Provides an isolated in-memory SQLite database per test (via a dependency
override) and helpers for building model instances and authenticated clients.
"""
from __future__ import annotations

import os
from typing import Dict

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Hermetic tests: force the rule-based fallback engine so the suite never calls
# the external Gemini API (deterministic, no network, no quota). Must run before
# any app import so the cached settings read this value.
os.environ["GOOGLE_API_KEY"] = ""

# Importing the models package registers every table on Base.metadata.
import app.models  # noqa: F401,E402
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.financial_profile import FinancialProfile
from app.models.loan import Loan
from app.models.user import User


@pytest.fixture()
def client() -> TestClient:
    """Yield a TestClient backed by a fresh in-memory database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=engine, autoflush=False, autocommit=False, expire_on_commit=False
    )
    Base.metadata.create_all(bind=engine)

    def _override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    # Not used as a context manager: we skip the app lifespan so the real
    # on-disk database is never created during tests.
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def register_and_login(
    client: TestClient,
    name: str = "Test Borrower",
    email: str = "test@example.com",
    password: str = "secret123",
) -> Dict[str, str]:
    """Register a user, log in, and return an Authorization header dict."""
    client.post("/register", json={"name": name, "email": email, "password": password})
    resp = client.post("/login", json={"email": email, "password": password})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def auth_headers(client: TestClient) -> Dict[str, str]:
    """Authorization header for a freshly registered user."""
    return register_and_login(client)


# --- Lightweight (unpersisted) model factories for pure engine unit tests ---

def make_user(monthly_income: float, monthly_expenses: float) -> User:
    """Build an in-memory User with an attached financial profile."""
    user = User(name="Engine Test", email="engine@example.com", password="x")
    user.profile = FinancialProfile(
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        existing_debts=0.0,
        lump_sum_available=0.0,
        financial_health_score=0.0,
    )
    return user


def make_loan(
    loan_id: int,
    *,
    outstanding: float = 100000.0,
    interest_rate: float = 10.0,
    emi: float = 5000.0,
    overdue_months: int = 0,
    lender_name: str = "Test Bank",
    loan_type: str = "Personal Loan",
) -> Loan:
    """Build an in-memory Loan with an explicit id (not persisted)."""
    loan = Loan(
        lender_name=lender_name,
        loan_type=loan_type,
        loan_amount=outstanding,
        outstanding_amount=outstanding,
        interest_rate=interest_rate,
        emi=emi,
        overdue_months=overdue_months,
    )
    loan.loan_id = loan_id
    return loan
