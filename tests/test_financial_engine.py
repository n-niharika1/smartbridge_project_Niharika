"""Unit tests for the pure financial-engine algorithms."""
from __future__ import annotations

from app.services.financial_engine import (
    calculate_financial_health,
    calculate_loan_priority,
    simulate_debt_timeline,
)
from tests.conftest import make_loan, make_user


def test_financial_health_high_stress():
    user = make_user(monthly_income=60000, monthly_expenses=25000)
    loans = [make_loan(1, outstanding=80000, emi=40000, overdue_months=3)]

    health = calculate_financial_health(user, loans)

    assert health.total_emi == 40000
    assert health.total_outstanding == 80000
    assert health.surplus == -5000  # 60000 - 25000 - 40000
    assert health.emi_ratio_percent == 66.67
    assert health.debt_to_income_percent == 133.33
    assert health.stress_level == "High"
    assert health.total_loans == 1


def test_financial_health_stress_bands():
    # EMI ratio exactly 40% -> Medium (30..50).
    medium = calculate_financial_health(
        make_user(100000, 0), [make_loan(1, emi=40000)]
    )
    assert medium.stress_level == "Medium"

    # EMI ratio 20% -> Low.
    low = calculate_financial_health(make_user(100000, 0), [make_loan(1, emi=20000)])
    assert low.stress_level == "Low"


def test_financial_health_zero_income_is_safe():
    health = calculate_financial_health(make_user(0, 0), [make_loan(1, emi=5000)])
    assert health.emi_ratio_percent == 0.0
    assert health.debt_to_income_percent == 0.0
    assert health.stress_level == "Low"


def test_loan_priority_ordering_and_rules():
    loans = [
        make_loan(1, interest_rate=5, overdue_months=0),   # Low
        make_loan(2, interest_rate=10, overdue_months=0),  # Medium (>8%)
        make_loan(3, interest_rate=8, overdue_months=2),   # High (overdue)
    ]
    result = calculate_loan_priority(loans, emi_ratio=10)

    # Sorted High -> Medium -> Low.
    assert [item.priority for item in result] == ["High", "Medium", "Low"]
    assert result[0].loan_id == 3


def test_loan_priority_high_when_emi_ratio_high():
    loans = [make_loan(1, interest_rate=5, overdue_months=0)]
    result = calculate_loan_priority(loans, emi_ratio=60)  # >50 forces High
    assert result[0].priority == "High"


def test_debt_timeline_pays_down_to_zero():
    user = make_user(80000, 20000)
    loans = [make_loan(1, outstanding=50000, interest_rate=12, emi=10000)]

    timeline = simulate_debt_timeline(user, loans)

    assert timeline.months_to_debt_free > 0
    assert timeline.final_remaining_balance == 0.0
    assert len(timeline.timeline_preview) <= 12
    assert timeline.timeline_preview[0].month == 1


def test_debt_timeline_extra_payment_is_faster():
    user = make_user(80000, 20000)
    loans = [make_loan(1, outstanding=60000, interest_rate=12, emi=8000)]

    base = simulate_debt_timeline(user, loans, extra_payment=0)
    boosted = simulate_debt_timeline(user, loans, extra_payment=5000)

    assert boosted.months_to_debt_free < base.months_to_debt_free
