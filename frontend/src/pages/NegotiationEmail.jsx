import Sidebar from "../components/Sidebar";

function NegotiationEmail() {
  const savedResult = JSON.parse(localStorage.getItem("debtAnalysisResult"));

  return (
    <div className="app-layout">
      <Sidebar />

      <main className="page-content">
        <h1>Negotiation Email</h1>
        <p className="page-subtitle">
          Review AI-generated lender negotiation email based on borrower profile.
        </p>

        {!savedResult ? (
          <div className="empty-card">
            No negotiation email found. Please run settlement analysis first.
          </div>
        ) : (
          <div className="letter-panel dark-letter">
            <h2>AI Generated Negotiation Letter</h2>
            <pre>{savedResult.negotiationLetter}</pre>
          </div>
        )}
      </main>
    </div>
  );
}

export default NegotiationEmail;