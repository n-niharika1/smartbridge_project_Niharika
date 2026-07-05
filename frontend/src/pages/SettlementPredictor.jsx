import { useEffect, useState } from "react";
import Sidebar from "../components/Sidebar";
import LoanForm from "../components/LoanForm";
import LoadingSpinner from "../components/LoadingSpinner";
import ResultCards from "../components/ResultCards";
import DebtCharts from "../components/DebtCharts";
import { analyzeSettlement, apiErrorMessage } from "../services/finrelief";

function SettlementPredictor() {
  const [formData, setFormData] = useState({
    borrowerName: "",
    lenderName: "",
    loanType: "",
    outstandingAmount: "",
    emi: "",
    monthlyIncome: "",
    overdueMonths: "",
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  useEffect(() => {
    const savedForm = localStorage.getItem("debtFormData");
    const savedResult = localStorage.getItem("debtAnalysisResult");

    if (savedForm) setFormData(JSON.parse(savedForm));
    if (savedResult) setResult(JSON.parse(savedResult));
  }, []);

  const handleRun = async () => {
    setError("");
    setResult(null);

    if (
      !formData.borrowerName ||
      !formData.lenderName ||
      !formData.loanType ||
      !formData.outstandingAmount ||
      !formData.emi ||
      !formData.monthlyIncome ||
      !formData.overdueMonths
    ) {
      setError("Please fill all loan details before running analysis.");
      return;
    }

    if (formData.borrowerName.trim().length < 3) {
      setError("Borrower name must be at least 3 characters.");
      return;
    }

    if (formData.lenderName.trim().length < 2) {
      setError("Lender name must be valid.");
      return;
    }

    if (Number(formData.outstandingAmount) <= 0) {
      setError("Outstanding amount must be greater than 0.");
      return;
    }

    if (Number(formData.emi) <= 0) {
      setError("Monthly EMI must be greater than 0.");
      return;
    }

    if (Number(formData.monthlyIncome) <= 0) {
      setError("Monthly income must be greater than 0.");
      return;
    }

    if (Number(formData.emi) >= Number(formData.monthlyIncome)) {
      setError("Monthly EMI should be less than monthly income.");
      return;
    }

    if (Number(formData.overdueMonths) < 0) {
      setError("Overdue months cannot be negative.");
      return;
    }

    setLoading(true);

    try {
      // Run the real backend analysis (profile -> loan -> health -> settlement -> AI letter).
      const analysis = await analyzeSettlement(formData);

      const analysisResult = {
        emiRatio: analysis.emiRatio,
        monthlySurplus: analysis.monthlySurplus,
        debtStress: analysis.debtStress,
        settlementPercentage: analysis.settlementPercentage,
        settlementAmount: analysis.settlementAmount,
        aiRecommendation: analysis.aiRecommendation,
        negotiationLetter: analysis.negotiationLetter,
      };

      setResult(analysisResult);

      // Cache for the Dashboard / Negotiation / History pages (unchanged shapes).
      localStorage.setItem("debtFormData", JSON.stringify(formData));
      localStorage.setItem("debtAnalysisResult", JSON.stringify(analysisResult));

      const history = JSON.parse(localStorage.getItem("analysisHistory")) || [];

      history.unshift({
        borrowerName: formData.borrowerName,
        lenderName: formData.lenderName,
        loanType: formData.loanType,
        outstandingAmount: formData.outstandingAmount,
        monthlyIncome: formData.monthlyIncome,
        emi: formData.emi,
        overdueMonths: formData.overdueMonths,
        settlementPercentage: analysis.settlementPercentage,
        settlementAmount: analysis.settlementAmount,
        debtStress: analysis.debtStress,
        date: new Date().toLocaleString(),
      });

      localStorage.setItem("analysisHistory", JSON.stringify(history.slice(0, 20)));
    } catch (err) {
      setError(apiErrorMessage(err, "Analysis failed. Please try again."));
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setFormData({
      borrowerName: "",
      lenderName: "",
      loanType: "",
      outstandingAmount: "",
      emi: "",
      monthlyIncome: "",
      overdueMonths: "",
    });

    setError("");
    setResult(null);
    setLoading(false);

    localStorage.removeItem("debtFormData");
    localStorage.removeItem("debtAnalysisResult");
  };

  return (
    <div className="app-layout">
      <Sidebar />

      <main className="page-content">
        <h1>Settlement Predictor</h1>
        <p className="page-subtitle">
          Enter borrower loan details to generate settlement predictions.
        </p>

        <LoanForm
          formData={formData}
          setFormData={setFormData}
          onRun={handleRun}
          onClear={handleClear}
          loading={loading}
        />

        {loading && <LoadingSpinner />}
        {error && <div className="error-box">{error}</div>}

        <ResultCards result={result} />
        <DebtCharts result={result} formData={formData} />
      </main>
    </div>
  );
}

export default SettlementPredictor;