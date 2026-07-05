// FinRelief AI — API service layer.
//
// Wraps the FastAPI backend and maps its snake_case responses onto the
// camelCase shapes the existing UI components already expect, so the presentation
// components (DashboardCards, ResultCards, DebtCharts, ...) remain unchanged.

import api from "./api";

// ----------------------------------------------------------------------------
// Authentication
// ----------------------------------------------------------------------------

export async function registerUser({ name, email, password }) {
  const { data } = await api.post("/register", { name, email, password });
  return data;
}

export async function loginUser({ email, password }) {
  const { data } = await api.post("/login", { email, password });
  localStorage.setItem("token", data.access_token);
  return data;
}

export function logout() {
  localStorage.removeItem("token");
}

// ----------------------------------------------------------------------------
// Profile, loans and financial analysis
// ----------------------------------------------------------------------------

export async function updateProfile({
  monthly_income,
  monthly_expenses = 0,
  existing_debts = 0,
  lump_sum_available = 0,
}) {
  const { data } = await api.put("/update-profile", {
    monthly_income,
    monthly_expenses,
    existing_debts,
    lump_sum_available,
  });
  return data;
}

export async function addLoan(loan) {
  const { data } = await api.post("/add-loan", loan);
  return data;
}

export async function getFinancialHealth() {
  const { data } = await api.get("/financial-health");
  return data;
}

export async function getSettlementPredictions() {
  const { data } = await api.get("/settlement-predictor");
  return data;
}

export async function getNegotiationEmail(loanId) {
  const { data } = await api.get(`/generate-negotiation-email/${loanId}`);
  return data;
}

export async function getNegotiationStrategy() {
  const { data } = await api.get("/ai-negotiation-strategy");
  return data;
}

export async function getAiHistory() {
  const { data } = await api.get("/ai-history");
  return data;
}

// ----------------------------------------------------------------------------
// High-level orchestration used by the Settlement Predictor page
// ----------------------------------------------------------------------------

/**
 * A concise, human-friendly recommendation shown as a single paragraph in the
 * UI (the detailed, AI-generated content lives in the negotiation letter).
 */
function buildRecommendation(stressLevel) {
  if (stressLevel === "High") {
    return (
      "Your financial condition indicates high debt stress. We recommend " +
      "negotiating for a reduced settlement amount, requesting a waiver of overdue " +
      "penalties, and opting for flexible repayment options."
    );
  }
  if (stressLevel === "Medium") {
    return (
      "Your financial profile indicates moderate debt stress. You may negotiate " +
      "for a partial settlement along with a reduction in interest charges."
    );
  }
  return (
    "Your financial health is stable. Continue timely repayments or negotiate a " +
    "structured repayment plan for better financial management."
  );
}

/**
 * Run a full settlement analysis against the backend for the borrower's form
 * input, returning the camelCase result object the UI components consume.
 *
 * Flow (mirrors SRS Scenario 1): update profile -> add loan -> compute
 * financial health + settlement -> generate an AI negotiation letter.
 */
export async function analyzeSettlement(form) {
  await updateProfile({
    monthly_income: Number(form.monthlyIncome),
    monthly_expenses: 0,
    existing_debts: 0,
  });

  const loan = await addLoan({
    lender_name: form.lenderName,
    loan_type: form.loanType,
    loan_amount: Number(form.outstandingAmount),
    outstanding_amount: Number(form.outstandingAmount),
    interest_rate: Number(form.interestRate || 0),
    emi: Number(form.emi),
    overdue_months: Number(form.overdueMonths),
  });

  const health = await getFinancialHealth();
  const settlements = await getSettlementPredictions();
  const mine =
    settlements.find((s) => s.loan_id === loan.loan_id) || settlements[0] || null;
  const email = await getNegotiationEmail(loan.loan_id);

  return {
    loanId: loan.loan_id,
    emiRatio: health.emi_ratio_percent,
    monthlySurplus: health.surplus,
    debtStress: health.stress_level,
    settlementPercentage: mine ? mine.suggested_settlement_percentage : 0,
    settlementAmount: mine ? Math.round(mine.recommended_amount) : 0,
    riskCategory: mine ? mine.risk_category : "Low",
    aiRecommendation: buildRecommendation(health.stress_level),
    negotiationLetter: email.letter,
    aiSource: email.source,
  };
}

/** Extract a user-friendly message from an Axios/FastAPI error. */
export function apiErrorMessage(error, fallback = "Something went wrong.") {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
  return error?.message || fallback;
}
