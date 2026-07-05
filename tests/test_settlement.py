"""Unit tests for the settlement prediction engine."""
from __future__ import annotations

from app.services.settlement_service import predict_settlements
from tests.conftest import make_loan, make_user


def test_settlement_all_triggers_high_risk():
    # Overdue + high EMI ratio + high interest + high debt-to-income.
    user = make_user(monthly_income=10000, monthly_expenses=0)  # dti will be huge
    loans = [make_loan(1, outstanding=200000, interest_rate=18, emi=8000, overdue_months=4)]

    results = predict_settlements(user, loans, emi_ratio=80)
    r = results[0]

    # base 50 + 5 (overdue) + 5 (emi>50) + 5 (interest>12) + 5 (dti>80) = 70.
    assert r.suggested_settlement_percentage == 70.0
    # risk 20 + 15 + 10 + 15 = 60 -> High.
    assert r.risk_score == 60
    assert r.risk_category == "High"
    assert r.recommended_amount == round(200000 * 0.70, 2)


def test_settlement_no_triggers_is_base_low_risk():
    user = make_user(monthly_income=100000, monthly_expenses=0)
    loans = [make_loan(1, outstanding=50000, interest_rate=8, emi=5000, overdue_months=0)]

    r = predict_settlements(user, loans, emi_ratio=10)[0]

    assert r.suggested_settlement_percentage == 50.0
    assert r.risk_score == 0
    assert r.risk_category == "Low"


def test_settlement_percentage_always_within_band():
    user = make_user(monthly_income=1, monthly_expenses=0)
    loans = [
        make_loan(1, outstanding=500000, interest_rate=20, emi=10000, overdue_months=6),
        make_loan(2, outstanding=1000, interest_rate=5, emi=100, overdue_months=0),
    ]
    for r in predict_settlements(user, loans, emi_ratio=90):
        assert 40.0 <= r.suggested_settlement_percentage <= 75.0
