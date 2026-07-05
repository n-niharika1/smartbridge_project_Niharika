function DashboardCards({ result }) {
  return (
    <div className="dashboard-grid">
      <div className="dashboard-card">
        <h3>🏦 Loan Status</h3>
        <p>Active</p>
      </div>

      <div className="dashboard-card">
        <h3>💰 Financial Health</h3>
        <p>{result ? "Good" : "--"}</p>
      </div>

      <div className="dashboard-card">
        <h3>📈 AI Analysis</h3>
        <p>{result ? "Completed" : "Pending"}</p>
      </div>

      <div className="dashboard-card">
        <h3>🤝 Settlement</h3>
        <p>{result ? `${result.settlementPercentage}%` : "--"}</p>
      </div>
    </div>
  );
}

export default DashboardCards;