import Sidebar from "../components/Sidebar";

function KnowYourRights() {
  const rights = [
    {
      title: "Fair Debt Collection",
      description:
        "Borrowers have the right to be treated respectfully without harassment or abusive recovery practices.",
    },
    {
      title: "Loan Information",
      description:
        "You can request complete information regarding your loan balance, EMI schedule, and penalties.",
    },
    {
      title: "Settlement Negotiation",
      description:
        "You have the right to negotiate a settlement or repayment plan with your lender.",
    },
    {
      title: "Privacy Protection",
      description:
        "Your personal financial information must remain confidential and securely handled.",
    },
    {
      title: "Written Communication",
      description:
        "You may request written notices regarding outstanding dues and settlement offers.",
    },
    {
      title: "Legal Assistance",
      description:
        "You have the right to seek legal advice before signing any settlement agreement.",
    },
  ];

  return (
    <div className="app-layout">
      <Sidebar />

      <main className="page-content">
        <h1>Know Your Rights</h1>

        <p className="page-subtitle">
          Important borrower rights every customer should understand before
          negotiating debt settlements.
        </p>

        <div className="rights-grid">
          {rights.map((item, index) => (
            <div className="right-card" key={index}>
              <h3>{item.title}</h3>
              <p>{item.description}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}

export default KnowYourRights;