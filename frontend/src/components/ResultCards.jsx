function ResultCards({ result }) {
  if (!result) return null;

  return (
    <>
      <div className="result-section">
        <h2>Financial Health Analysis</h2>

        <div className="result-grid">
          <div className="result-card blue-card">
            <span className="card-icon">📊</span>
            <h3>EMI Ratio</h3>
            <p>{result.emiRatio}%</p>
            <small>Monthly EMI compared to income</small>
          </div>

          <div className="result-card green-card">
            <span className="card-icon">💰</span>
            <h3>Monthly Surplus</h3>
            <p>₹{result.monthlySurplus}</p>
            <small>Remaining income after EMI</small>
          </div>

          <div className="result-card orange-card">
            <span className="card-icon">⚠️</span>
            <h3>Debt Stress Level</h3>
            <p>{result.debtStress}</p>
            <small>Based on EMI burden</small>
          </div>

          <div className="result-card purple-card">
            <span className="card-icon">🤝</span>
            <h3>Settlement Suggestion</h3>
            <p>{result.settlementPercentage}%</p>
            <small>Recommended repayment range</small>
          </div>
        </div>
      </div>

      <div className="ai-panel">
        <h2>AI Settlement Recommendation</h2>
        <p>{result.aiRecommendation}</p>

        <h3>Suggested Settlement Amount</h3>
        <p className="settlement-amount">₹{result.settlementAmount}</p>
      </div>

      <div className="letter-panel">
        <h2>AI Generated Negotiation Letter</h2>
        <pre>{result.negotiationLetter}</pre>
      </div>
    </>
  );
}

export default ResultCards;