"""Financial engine — pure, deterministic financial-analysis algorithms.

This module is a faithful implementation of the algorithms specified in the
FinRelief AI SRS (Financial Engine Module):

* EMI-to-income ratio, debt-to-income ratio, monthly surplus and stress level.
* Loan-priority analysis (High / Medium / Low) with priority-based sorting.
* Debt-repayment timeline simulation (avalanche-style, highest balance first).

The functions operate on ORM objects but perform **no** database I/O, so they are
easily unit-tested and reused by multiple services (dashboard, settlement, etc.).
"""
from __future__ import annotations

from typing import List, Sequence

from app.models.loan import Loan
from app.models.user import User
from app.schemas.financial import (
    DebtTimelineOut,
    FinancialHealthOut,
    LoanPriorityItem,
    TimelinePoint,
)

# Priority ordering used when sorting loans (High settled/repaid first).
_PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

# Upper bound for the repayment simulation so an under-funded portfolio
# (payments never exceed accruing interest) cannot loop forever.
_MAX_SIMULATION_MONTHS = 240


def calculate_financial_health(user: User, loans: Sequence[Loan]) -> FinancialHealthOut:
    """Compute the borrower's core financial-health metrics.

    Mirrors the SRS ``calculate_financial_health`` function:

    * ``emi_ratio``   = (total EMI / monthly income) * 100
    * ``debt_to_income`` = (total outstanding / monthly income) * 100
    * ``surplus``     = monthly income - monthly expenses - total EMI
    * Stress level: EMI ratio > 50 -> High, >= 30 -> Medium, else Low.

    Args:
        user: The borrower (income/expenses sourced from the financial profile).
        loans: The borrower's loan portfolio.

    Returns:
        A :class:`FinancialHealthOut` with all computed metrics.
    """
    total_emi = sum(loan.emi for loan in loans)
    total_outstanding = sum(loan.outstanding_amount for loan in loans)
    monthly_income = user.monthly_income
    monthly_expenses = user.monthly_expenses

    surplus = monthly_income - monthly_expenses - total_emi

    if monthly_income > 0:
        emi_ratio = (total_emi / monthly_income) * 100
        debt_to_income = (total_outstanding / monthly_income) * 100
    else:
        emi_ratio = 0.0
        debt_to_income = 0.0

    # Stress-level logic:  <30 -> Low,  30..50 -> Medium,  >50 -> High.
    if emi_ratio > 50:
        stress_level = "High"
    elif emi_ratio >= 30:
        stress_level = "Medium"
    else:
        stress_level = "Low"

    return FinancialHealthOut(
        total_emi=round(total_emi, 2),
        total_outstanding=round(total_outstanding, 2),
        surplus=round(surplus, 2),
        emi_ratio_percent=round(emi_ratio, 2),
        debt_to_income_percent=round(debt_to_income, 2),
        stress_level=stress_level,
        total_loans=len(loans),
    )


def calculate_loan_priority(
    loans: Sequence[Loan], emi_ratio: float = 0.0
) -> List[LoanPriorityItem]:
    """Assign a settlement/repayment priority to each loan and sort High-first.

    Mirrors the SRS ``calculate_loan_priority`` rules:

    * **High**   if the loan is overdue, its interest rate > 12%, or the
      borrower's overall EMI ratio > 50%.
    * **Medium** if the interest rate > 8% or the loan is overdue.
    * **Low**    otherwise.

    Args:
        loans: The borrower's loan portfolio.
        emi_ratio: The borrower's overall EMI-to-income ratio (percentage).

    Returns:
        A list of :class:`LoanPriorityItem`, ordered High -> Medium -> Low.
    """
    priority_list: List[LoanPriorityItem] = []

    for loan in loans:
        is_overdue = loan.overdue_months > 0
        high_interest = loan.interest_rate > 12
        high_emi_ratio = emi_ratio > 50

        if is_overdue or high_interest or high_emi_ratio:
            priority = "High"
        elif loan.interest_rate > 8 or loan.overdue_months > 0:
            priority = "Medium"
        else:
            priority = "Low"

        priority_list.append(
            LoanPriorityItem(
                loan_id=loan.loan_id,
                lender_name=loan.lender_name,
                outstanding_amount=round(loan.outstanding_amount, 2),
                interest_rate=loan.interest_rate,
                overdue_months=loan.overdue_months,
                emi=round(loan.emi, 2),
                priority=priority,
            )
        )

    priority_list.sort(key=lambda item: _PRIORITY_ORDER[item.priority])
    return priority_list


def simulate_debt_timeline(
    user: User, loans: Sequence[Loan], extra_payment: float = 0.0
) -> DebtTimelineOut:
    """Simulate month-by-month debt repayment until debt-free (or the cap).

    Mirrors the SRS ``simulate_debt_timeline`` function. Each month, interest
    accrues on every outstanding balance, the loan's EMI is applied, and any
    ``extra_payment`` is directed at the largest remaining balance (avalanche).

    Args:
        user: The borrower (unused for maths but kept for signature parity/future
            per-borrower repayment-capacity rules).
        loans: The borrower's loan portfolio.
        extra_payment: Additional monthly amount applied to the top-priority loan.

    Returns:
        A :class:`DebtTimelineOut` with the number of months to become debt-free,
        the final remaining balance, and a 12-month preview.
    """
    loan_data = [
        {
            "loan_id": loan.loan_id,
            "balance": float(loan.outstanding_amount),
            "interest_rate": float(loan.interest_rate),
            "emi": float(loan.emi),
        }
        for loan in loans
    ]

    months = 0
    total_balance = 0.0
    timeline: List[TimelinePoint] = []

    while any(item["balance"] > 0 for item in loan_data) and months < _MAX_SIMULATION_MONTHS:
        months += 1
        total_balance = 0.0

        # Attack the largest balance first each month (extra payment target).
        loan_data.sort(key=lambda item: item["balance"], reverse=True)

        for index, loan in enumerate(loan_data):
            if loan["balance"] <= 0:
                continue

            monthly_interest = (loan["interest_rate"] / 100) / 12
            loan["balance"] += loan["balance"] * monthly_interest

            payment = loan["emi"]
            if extra_payment > 0 and index == 0:
                payment += extra_payment

            loan["balance"] -= payment
            if loan["balance"] < 0:
                loan["balance"] = 0.0

            total_balance += loan["balance"]

        timeline.append(
            TimelinePoint(month=months, remaining_balance=round(total_balance, 2))
        )

    return DebtTimelineOut(
        months_to_debt_free=months,
        final_remaining_balance=round(total_balance, 2),
        timeline_preview=timeline[:12],
    )
