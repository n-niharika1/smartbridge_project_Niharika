"""Rule-based fallback engine for AI negotiation content.

Provides deterministic, professional-quality negotiation strategies and
settlement-request letters when the Gemini API is unavailable, guaranteeing the
platform's AI features always work (per the SRS Fallback Logic requirement).
"""
from __future__ import annotations

from typing import Tuple

from app.ai.context import BorrowerContext, LoanContext

# Stress-level specific guidance reused across strategy and letters.
_STRESS_GUIDANCE = {
    "High": (
        "Your EMI burden is very high relative to your income, indicating severe "
        "debt stress. Aggressive but respectful settlement negotiation and penalty "
        "waivers are strongly advised."
    ),
    "Medium": (
        "Your debt load is moderate. Partial settlements and interest-rate or "
        "penalty reductions are realistic outcomes to pursue."
    ),
    "Low": (
        "Your finances are relatively stable. You can negotiate structured "
        "repayment or modest settlements from a position of strength."
    ),
}


def _priority_note(loan: LoanContext) -> str:
    """Return a short reason a loan is (or isn't) a repayment priority."""
    reasons = []
    if loan.overdue_months > 0:
        reasons.append(f"{loan.overdue_months} month(s) overdue")
    if loan.interest_rate > 12:
        reasons.append(f"high interest ({loan.interest_rate:.1f}%)")
    if not reasons:
        return "manageable terms"
    return ", ".join(reasons)


def build_strategy(context: BorrowerContext) -> str:
    """Build a structured, rule-based negotiation strategy.

    Args:
        context: The borrower's financial snapshot and loans.

    Returns:
        A multi-section strategy string.
    """
    guidance = _STRESS_GUIDANCE.get(context.stress_level, _STRESS_GUIDANCE["Low"])

    lump_sum_note = (
        f" You have Rs.{context.lump_sum_available:,.0f} available as a lump sum, "
        "which can be offered as a one-time full-and-final settlement to strengthen "
        "your negotiating position."
        if context.lump_sum_available > 0
        else ""
    )

    if not context.loans:
        return (
            "FINANCIAL ASSESSMENT\n"
            f"{context.name}, no loans are currently on record, so a debt-negotiation "
            "strategy cannot be tailored yet.\n\n"
            "NEXT STEP\n"
            "Add your loan accounts (lender, outstanding amount, EMI, interest rate "
            "and overdue months) so FinRelief AI can generate a personalised "
            "settlement and negotiation plan."
        )

    # Loans arrive already priority-sorted (High first) from the engine.
    priority_lines = "\n".join(
        f"{index}. {loan.lender_name} ({loan.loan_type}) - "
        f"outstanding Rs.{loan.outstanding_amount:,.0f}; priority driver: "
        f"{_priority_note(loan)}. Target settlement ~{loan.settlement_percentage:.0f}% "
        f"(Rs.{loan.recommended_amount:,.0f})."
        for index, loan in enumerate(context.loans, start=1)
    )

    return (
        "FINANCIAL ASSESSMENT\n"
        f"{context.name}, your monthly surplus is Rs.{context.surplus:,.0f} with an "
        f"EMI-to-income ratio of {context.emi_ratio_percent:.1f}% and a "
        f"debt-to-income ratio of {context.debt_to_income_percent:.1f}%. "
        f"Overall stress level: {context.stress_level}. {guidance}{lump_sum_note}\n\n"
        "PRIORITISATION\n"
        f"{priority_lines}\n\n"
        "NEGOTIATION TACTICS\n"
        "- Open by explaining your genuine hardship with concrete figures.\n"
        "- Propose the suggested settlement percentages above as a one-time payment.\n"
        "- Request written waiver of late-payment penalties and accrued charges.\n"
        "- Ask for the agreed terms in writing before making any payment.\n\n"
        "DOCUMENTS TO PREPARE\n"
        "- Proof of income and monthly expenses.\n"
        "- Latest loan statements and outstanding balances.\n"
        "- A short written hardship explanation.\n\n"
        "CAUTIONS\n"
        "- Never pay before receiving written confirmation of settlement terms.\n"
        "- Confirm whether settlement will be reported to credit bureaus.\n"
        "- You have the right to fair, harassment-free communication and to seek "
        "legal advice before signing any agreement."
    )


def build_email(context: BorrowerContext, loan: LoanContext) -> Tuple[str, str]:
    """Build a rule-based settlement-request letter for one loan.

    Args:
        context: The borrower's financial snapshot.
        loan: The specific loan the letter concerns.

    Returns:
        A ``(subject, letter_body)`` tuple.
    """
    subject = (
        f"Settlement Request for {loan.loan_type} Account - {context.name}"
    )

    overdue_clause = (
        f" My account is currently {loan.overdue_months} month(s) overdue, which I "
        "sincerely regret and wish to resolve responsibly."
        if loan.overdue_months > 0
        else ""
    )

    letter = (
        f"To: {loan.lender_name} - Settlement Department\n"
        f"Subject: {subject}\n\n"
        "Dear Sir/Madam,\n\n"
        f"I am {context.name}, holder of a {loan.loan_type} account with "
        f"{loan.lender_name}, with an outstanding balance of "
        f"Rs.{loan.outstanding_amount:,.0f}.{overdue_clause}\n\n"
        "Due to my current financial circumstances, I am finding it difficult to "
        "continue repayment on the original schedule. My monthly income is "
        f"Rs.{context.monthly_income:,.0f} against monthly expenses of "
        f"Rs.{context.monthly_expenses:,.0f}, leaving a limited surplus of "
        f"Rs.{context.surplus:,.0f}. My present EMI on this account is "
        f"Rs.{loan.emi:,.0f}.\n\n"
        "In good faith, I request your consideration of a one-time settlement of "
        f"approximately {loan.settlement_percentage:.0f}% of the outstanding balance, "
        f"i.e. about Rs.{loan.recommended_amount:,.0f}, in full and final settlement "
        "of this account. I also kindly request a waiver of any accrued penalties and "
        "late-payment charges.\n\n"
        "I would be grateful to receive written confirmation of the agreed terms "
        "before proceeding with payment. I am fully committed to resolving this "
        "matter amicably and responsibly.\n\n"
        "Thank you for your understanding and support.\n\n"
        "Sincerely,\n"
        f"{context.name}"
    )

    return subject, letter
