import Topbar from "../components/Topbar";
import Sidebar from "../components/Sidebar";
import { useNavigate } from "react-router-dom";import DashboardCards from "../components/DashboardCards";
import DebtCharts from "../components/DebtCharts";

function Dashboard() {
    const navigate = useNavigate();
  const savedResult = JSON.parse(localStorage.getItem("debtAnalysisResult"));
  const savedForm = JSON.parse(localStorage.getItem("debtFormData"));
  const history = JSON.parse(localStorage.getItem("analysisHistory")) || [];

  return (
    <div className="app-layout">
      <Sidebar />

      <main className="page-content">
        <Topbar title="Financial Dashboard" />
        <p className="page-subtitle">
          View borrower financial overview, debt stress and settlement insights.
        </p>
        <div className="summary-grid">
  <div className="summary-card">
    <h4>👤 Borrower</h4>
    <p>{savedForm?.borrowerName || "Nanda Gopal"}</p>
  </div>

  <div className="summary-card">
    <h4>🏦 Loan Type</h4>
    <p>{savedForm?.loanType || "Personal Loan"}</p>
  </div>

  <div className="summary-card">
    <h4>📅 Last Analysis</h4>
    <p>Just Now</p>
  </div>

  <div className="summary-card">
    <h4>🟢 Account</h4>
    <p>Active</p>
  </div>
</div>

        <DashboardCards result={savedResult} />
        <div className="ai-engine-card">
  <div>
    <h2>🤖 AI Engine Status</h2>
    <p>Real-time AI settlement intelligence system</p>
  </div>

  <div className="ai-engine-grid">
    <div>
      <span>Status</span>
      <strong>🟢 Online</strong>
    </div>

    <div>
      <span>Model</span>
      <strong>FinRelief AI v1.0</strong>
    </div>

    <div>
      <span>Confidence</span>
      <strong>95%</strong>
    </div>

    <div>
      <span>Response Time</span>
      <strong>0.82 sec</strong>
    </div>
  </div>
</div>

        {!savedResult || !savedForm ? (
          <div className="empty-card">
            No financial analysis found. Go to Settlement Predictor to run
            analysis.
          </div>
        ) : (
          <>
            <div className="dashboard-detail-grid">
              <div className="detail-card">
                <h3>Monthly Income</h3>
                <p>₹{savedForm.monthlyIncome}</p>
              </div>

              <div className="detail-card">
                <h3>Monthly EMI</h3>
                <p>₹{savedForm.emi}</p>
              </div>

              <div className="detail-card">
                <h3>Outstanding Amount</h3>
                <p>₹{savedForm.outstandingAmount}</p>
              </div>

              <div className="detail-card">
                <h3>Settlement Amount</h3>
                <p>₹{savedResult.settlementAmount}</p>
              </div>
            </div>

            <DebtCharts result={savedResult} formData={savedForm} />

           <div className="ai-insight-card">
  <div className="ai-insight-header">
    <span>🤖</span>
    <div>
      <h2>AI Financial Recommendation</h2>
      <p>Personalized borrower recovery guidance</p>
    </div>
  </div>

  <div className="ai-insight-body">
    <div>
      <h3>Debt Stress</h3>
      <p>{savedResult.debtStress}</p>
    </div>

    <div>
      <h3>Suggested Settlement</h3>
      <p>₹{savedResult.settlementAmount}</p>
    </div>

    <div>
      <h3>Confidence</h3>
      <p>95%</p>
    </div>
  </div>

  <p className="ai-message">{savedResult.aiRecommendation}</p>
</div>
          </>
        )}

        {history.length > 0 && (
          <div className="recent-card">
            <h2>Recent Analysis</h2>
            <p>
              Latest borrower: <strong>{history[0].borrowerName}</strong>
            </p>
            <p>
              Debt Stress: <strong>{history[0].debtStress}</strong>
            </p>
            <p>
              Settlement: <strong>{history[0].settlementPercentage}%</strong>
            </p>
          </div>
        )}
      </main>
    </div>
  );
}
<div className="quick-actions">
  <h2>⚡ Quick Actions</h2>

  <div className="quick-grid">

    <button
      onClick={() => navigate("/settlement")}
      className="quick-btn"
    >
      📊 Run New Analysis
    </button>

    <button
      onClick={() => navigate("/negotiation-email")}
      className="quick-btn"
    >
      📧 Generate Negotiation Letter
    </button>

    <button
      onClick={() => navigate("/history")}
      className="quick-btn"
    >
      📂 View Analysis History
    </button>

    <button
      onClick={() => window.print()}
      className="quick-btn"
    >
      📄 Download Report
    </button>

  </div>
</div>

export default Dashboard;