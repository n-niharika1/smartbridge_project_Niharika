import Sidebar from "../components/Sidebar";

function History() {
  const history =
    JSON.parse(localStorage.getItem("analysisHistory")) || [];

  return (
    <div className="app-layout">
      <Sidebar />

      <main className="page-content">
        <h1>Analysis History</h1>

        <p className="page-subtitle">
          Review all previous AI-generated settlement analyses.
        </p>

        {history.length === 0 ? (
          <div className="empty-card">
            No previous analyses found.
          </div>
        ) : (
          <div className="history-grid">
            {history.map((item, index) => (
              <div className="history-card" key={index}>
                <h3>{item.borrowerName}</h3>

                <p>
                  <strong>Loan:</strong> {item.loanType}
                </p>

                <p>
                  <strong>Outstanding:</strong> ₹
                  {item.outstandingAmount}
                </p>

                <p>
                  <strong>Settlement:</strong>{" "}
                  {item.settlementPercentage}%
                </p>

                <p>
                  <strong>Status:</strong> {item.debtStress}
                </p>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

export default History;