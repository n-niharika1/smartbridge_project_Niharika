"""Settlement prediction engine and persistence.

Implements the SRS Settlement Prediction System: for every loan it derives a
recommended settlement percentage (clamped 40-75%), a numeric risk score, and a
risk category (Low / Medium / High) from the borrower's overdue status, EMI
burden, interest rate and debt-to-income ratio.

The pure calculation (:func:`predict_settlements`) is separated from persistence
(:func:`store_settlements`) so the maths can be unit-tested in isolation and the
same results can be both returned to the client and saved as ``SettlementRecord``
rows for AI-history / analytics.
"""
from __future__ import annotations

from typing import Dict, List, Sequence

from sqlalchemy.orm import Session

from app.models.loan import Loan
from app.models.settlement_record import SettlementRecord
from app.models.user import User
from app.repositories.settlement_repo import SettlementRepository
from app.schemas.settlement import SettlementResult
from app.services.financial_engine import calculate_loan_priority

# Settlement bounds and base value, per the SRS.
_BASE_SETTLEMENT = 50.0
_MIN_SETTLEMENT = 40.0
_MAX_SETTLEMENT = 75.0

# Risk-category thresholds, per the SRS.
_RISK_HIGH_THRESHOLD = 40
_RISK_MEDIUM_THRESHOLD = 20


def _debt_to_income(total_outstanding: float, monthly_income: float) -> float:
    """Return debt-to-income as a percentage (0 when income is unknown)."""
    if monthly_income > 0:
        return (total_outstanding / monthly_income) * 100
    return 0.0


def predict_settlements(
    user: User, loans: Sequence[Loan], emi_ratio: float
) -> List[SettlementResult]:
    """Compute a settlement recommendation for each loan.

    Scoring rules (each adds to the settlement percentage and the risk score):

    * overdue loan               -> +5% settlement, +20 risk
    * EMI ratio > 50%            -> +5% settlement, +15 risk
    * interest rate > 12%        -> +5% settlement, +10 risk
    * debt-to-income > 80%       -> +5% settlement, +15 risk

    The settlement percentage is then clamped to the 40-75% band, and the risk
    category is derived from the accumulated score.

    Args:
        user: The borrower (used for the debt-to-income calculation).
        loans: The borrower's loan portfolio.
        emi_ratio: The borrower's overall EMI-to-income ratio (percentage).

    Returns:
        One :class:`SettlementResult` per loan.
    """
    total_outstanding = sum(loan.outstanding_amount for loan in loans)
    debt_to_income = _debt_to_income(total_outstanding, user.monthly_income)

    results: List[SettlementResult] = []

    for loan in loans:
        settlement = _BASE_SETTLEMENT
        risk_score = 0

        if loan.overdue_months > 0:
            settlement += 5
            risk_score += 20

        if emi_ratio > 50:
            settlement += 5
            risk_score += 15

        if loan.interest_rate > 12:
            settlement += 5
            risk_score += 10

        if debt_to_income > 80:
            settlement += 5
            risk_score += 15

        # Clamp settlement into the allowed band.
        settlement = max(_MIN_SETTLEMENT, min(_MAX_SETTLEMENT, settlement))

        if risk_score >= _RISK_HIGH_THRESHOLD:
            risk_category = "High"
        elif risk_score >= _RISK_MEDIUM_THRESHOLD:
            risk_category = "Medium"
        else:
            risk_category = "Low"

        recommended_amount = round(loan.outstanding_amount * settlement / 100, 2)

        results.append(
            SettlementResult(
                loan_id=loan.loan_id,
                lender_name=loan.lender_name,
                outstanding_amount=round(loan.outstanding_amount, 2),
                interest_rate=loan.interest_rate,
                emi=round(loan.emi, 2),
                suggested_settlement_percentage=round(settlement, 2),
                recommended_amount=recommended_amount,
                risk_score=risk_score,
                risk_category=risk_category,
            )
        )

    return results


def store_settlements(
    db: Session, user: User, loans: Sequence[Loan], emi_ratio: float
) -> List[SettlementResult]:
    """Compute settlements and persist them as fresh ``SettlementRecord`` rows.

    Any previous settlement records for the user are removed first so the stored
    set always reflects the current loan portfolio. The ``priority_level`` stored
    on each record is taken from the loan-priority analysis.

    Args:
        db: Active database session.
        user: The borrower.
        loans: The borrower's loan portfolio.
        emi_ratio: The borrower's overall EMI-to-income ratio (percentage).

    Returns:
        The computed settlement results (also returned to the API caller).
    """
    results = predict_settlements(user, loans, emi_ratio)

    # Map each loan to its computed priority for the record's priority_level.
    priorities: Dict[int, str] = {
        item.loan_id: item.priority
        for item in calculate_loan_priority(loans, emi_ratio)
    }

    repo = SettlementRepository(db)
    repo.delete_for_user(user.user_id)

    records = [
        SettlementRecord(
            user_id=user.user_id,
            loan_id=result.loan_id,
            settlement_prediction=(
                f"{result.suggested_settlement_percentage:.0f}% settlement "
                f"recommended ({result.risk_category} risk)"
            ),
            recommended_amount=result.recommended_amount,
            suggested_settlement_percentage=result.suggested_settlement_percentage,
            risk_score=result.risk_score,
            risk_category=result.risk_category,
            priority_level=priorities.get(result.loan_id, "Low"),
        )
        for result in results
    ]

    if records:
        repo.bulk_create(records)

    return results
