"""Prompt-engineering templates for AI negotiation strategy and letters.

These builders render deterministic, well-structured prompts from a
:class:`BorrowerContext`. Keeping prompts isolated here (separate from API calls
and business logic) makes them easy to review, tune and version.
"""
from __future__ import annotations

from app.ai.context import BorrowerContext, LoanContext


def _format_loan_line(loan: LoanContext) -> str:
    """Render one loan as a compact bullet for inclusion in a prompt."""
    overdue = (
        f"{loan.overdue_months} month(s) overdue"
        if loan.overdue_months > 0
        else "current (not overdue)"
    )
    return (
        f"- {loan.lender_name} ({loan.loan_type}): "
        f"outstanding Rs.{loan.outstanding_amount:,.0f}, "
        f"EMI Rs.{loan.emi:,.0f}, interest {loan.interest_rate:.1f}%, {overdue}. "
        f"Suggested settlement {loan.settlement_percentage:.0f}% "
        f"(~Rs.{loan.recommended_amount:,.0f}), {loan.risk_category} risk."
    )


def _borrower_summary(context: BorrowerContext) -> str:
    """Render the borrower's financial snapshot as prompt context."""
    return (
        f"Borrower: {context.name}\n"
        f"Monthly income: Rs.{context.monthly_income:,.0f}\n"
        f"Monthly expenses: Rs.{context.monthly_expenses:,.0f}\n"
        f"Monthly surplus: Rs.{context.surplus:,.0f}\n"
        f"EMI-to-income ratio: {context.emi_ratio_percent:.1f}%\n"
        f"Debt-to-income ratio: {context.debt_to_income_percent:.1f}%\n"
        f"Financial stress level: {context.stress_level}\n"
        f"Total outstanding debt: Rs.{context.total_outstanding:,.0f}\n"
        f"Lump sum available for settlement: Rs.{context.lump_sum_available:,.0f}\n"
        f"Number of loans: {len(context.loans)}"
    )


def build_strategy_prompt(context: BorrowerContext) -> str:
    """Build the prompt for an overall debt-negotiation strategy.

    Args:
        context: The borrower's financial snapshot and loans.

    Returns:
        A fully-rendered prompt string for the language model.
    """
    loan_lines = "\n".join(_format_loan_line(loan) for loan in context.loans) or (
        "- No loans on record yet."
    )

    return (
        "You are FinRelief AI, a professional and empathetic debt-relief and "
        "financial-recovery advisor. Using the borrower's financial profile "
        "below, produce a clear, actionable debt-negotiation strategy.\n\n"
        "FINANCIAL PROFILE\n"
        f"{_borrower_summary(context)}\n\n"
        "LOAN PORTFOLIO\n"
        f"{loan_lines}\n\n"
        "Write the strategy with these sections:\n"
        "1. Financial Assessment - a short, plain-language read of their situation.\n"
        "2. Prioritisation - which loans to tackle first and why.\n"
        "3. Negotiation Tactics - concrete talking points and settlement ranges.\n"
        "4. Documents to Prepare - what to gather before contacting lenders.\n"
        "5. Cautions - realistic risks and borrower rights to keep in mind.\n\n"
        "Be specific, reference the numbers above, keep a supportive tone, and do "
        "not invent data that is not provided."
    )


def build_email_prompt(context: BorrowerContext, loan: LoanContext) -> str:
    """Build the prompt for a lender-specific settlement request letter.

    Args:
        context: The borrower's financial snapshot.
        loan: The specific loan the letter concerns.

    Returns:
        A fully-rendered prompt string for the language model.
    """
    return (
        "You are FinRelief AI, drafting a professional settlement-request letter "
        "on behalf of a borrower to their lender. Use a respectful, formal tone.\n\n"
        "BORROWER FINANCIAL CONTEXT\n"
        f"{_borrower_summary(context)}\n\n"
        "LOAN THIS LETTER CONCERNS\n"
        f"{_format_loan_line(loan)}\n\n"
        f"Write a complete letter addressed to the {loan.lender_name} settlement "
        "department that:\n"
        f"- Identifies the borrower ({context.name}) and the {loan.loan_type} account.\n"
        "- Explains their genuine financial hardship using the figures above.\n"
        f"- Proposes a one-time settlement of about {loan.settlement_percentage:.0f}% "
        f"(approximately Rs.{loan.recommended_amount:,.0f}) of the outstanding balance.\n"
        "- Requests a waiver of penalties and a written confirmation of terms.\n"
        "- Closes courteously with a willingness to cooperate.\n\n"
        "Return only the letter text, ready to send."
    )
