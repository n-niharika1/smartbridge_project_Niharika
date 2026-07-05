"""AI negotiation service — orchestration and persistence.

Ties together the financial/settlement engines, the Gemini client, the prompt
templates and the rule-based fallback engine to produce:

* an overall debt-negotiation strategy, and
* a lender-specific settlement-request letter for a single loan.

Every generation is recorded in ``ai_history`` with its ``source``
("gemini" or "fallback") so the History page can display past AI outputs.
"""
from __future__ import annotations

from typing import Dict, List, Sequence

from sqlalchemy.orm import Session

from app.ai import fallback_engine, gemini_client
from app.ai.context import BorrowerContext, LoanContext
from app.ai.prompts import build_email_prompt, build_strategy_prompt
from app.core.exceptions import NotFoundError
from app.models.loan import Loan
from app.models.user import User
from app.repositories.ai_history_repo import AIHistoryRepository
from app.repositories.loan_repo import LoanRepository
from app.schemas.ai import NegotiationEmailOut, NegotiationStrategyOut
from app.schemas.settlement import SettlementResult
from app.services.financial_engine import calculate_financial_health
from app.services.settlement_service import predict_settlements


def _build_context(user: User, loans: Sequence[Loan]) -> BorrowerContext:
    """Assemble the borrower + loan context used by prompts and fallback."""
    health = calculate_financial_health(user, loans)
    settlements = predict_settlements(user, loans, health.emi_ratio_percent)
    by_loan: Dict[int, SettlementResult] = {s.loan_id: s for s in settlements}

    loan_contexts: List[LoanContext] = []
    for loan in loans:
        result = by_loan[loan.loan_id]
        loan_contexts.append(
            LoanContext(
                loan_id=loan.loan_id,
                lender_name=loan.lender_name,
                loan_type=loan.loan_type,
                outstanding_amount=round(loan.outstanding_amount, 2),
                interest_rate=loan.interest_rate,
                emi=round(loan.emi, 2),
                overdue_months=loan.overdue_months,
                settlement_percentage=result.suggested_settlement_percentage,
                recommended_amount=result.recommended_amount,
                risk_category=result.risk_category,
            )
        )

    return BorrowerContext(
        name=user.name,
        monthly_income=user.monthly_income,
        monthly_expenses=user.monthly_expenses,
        surplus=health.surplus,
        emi_ratio_percent=health.emi_ratio_percent,
        debt_to_income_percent=health.debt_to_income_percent,
        stress_level=health.stress_level,
        total_outstanding=health.total_outstanding,
        lump_sum_available=user.lump_sum_available,
        loans=loan_contexts,
    )


def generate_strategy(db: Session, user: User) -> NegotiationStrategyOut:
    """Generate (and persist) an overall debt-negotiation strategy.

    Tries Gemini first; on any failure or missing key, uses the rule-based
    fallback engine. The result is recorded in ``ai_history``.

    Args:
        db: Active database session.
        user: The authenticated borrower.

    Returns:
        A :class:`NegotiationStrategyOut` with the source and strategy text.
    """
    loans = LoanRepository(db).list_for_user(user.user_id)
    context = _build_context(user, loans)

    strategy = gemini_client.generate_text(build_strategy_prompt(context))
    if strategy:
        source = "gemini"
    else:
        source = "fallback"
        strategy = fallback_engine.build_strategy(context)

    AIHistoryRepository(db).create(
        user_id=user.user_id,
        interaction_type="strategy",
        source=source,
        negotiation_strategy=strategy,
        ai_response=strategy,
    )

    return NegotiationStrategyOut(source=source, strategy=strategy)


def generate_email(db: Session, user: User, loan_id: int) -> NegotiationEmailOut:
    """Generate (and persist) a lender-specific settlement-request letter.

    Args:
        db: Active database session.
        user: The authenticated borrower.
        loan_id: The loan the letter concerns (ownership is enforced).

    Returns:
        A :class:`NegotiationEmailOut` with the source, subject and letter.

    Raises:
        NotFoundError: If the loan does not exist or is not owned by the user.
    """
    loan_repo = LoanRepository(db)
    target = loan_repo.get_for_user(user.user_id, loan_id)
    if target is None:
        raise NotFoundError("Loan not found.")

    loans = loan_repo.list_for_user(user.user_id)
    context = _build_context(user, loans)
    loan_context = next(item for item in context.loans if item.loan_id == loan_id)

    # Derive a consistent subject; Gemini fills the body, fallback fills both.
    subject = f"Settlement Request for {loan_context.loan_type} Account - {user.name}"

    letter = gemini_client.generate_text(build_email_prompt(context, loan_context))
    if letter:
        source = "gemini"
    else:
        source = "fallback"
        subject, letter = fallback_engine.build_email(context, loan_context)

    AIHistoryRepository(db).create(
        user_id=user.user_id,
        interaction_type="email",
        source=source,
        settlement_letter=letter,
        ai_response=letter,
    )

    return NegotiationEmailOut(
        source=source,
        loan_id=loan_id,
        lender_name=loan_context.lender_name,
        subject=subject,
        letter=letter,
    )
