function LoanForm({ formData, setFormData, onRun, onClear, loading }) {
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  return (
    <div className="form-card">
      <h2>Loan Details</h2>

      <div className="form-grid">
        <input name="borrowerName" placeholder="Borrower Name" value={formData.borrowerName} onChange={handleChange} />
        <input name="lenderName" placeholder="Lender Name" value={formData.lenderName} onChange={handleChange} />

        <select name="loanType" value={formData.loanType} onChange={handleChange}>
          <option value="">Select Loan Type</option>
          <option value="Personal Loan">Personal Loan</option>
          <option value="Home Loan">Home Loan</option>
          <option value="Education Loan">Education Loan</option>
          <option value="Credit Card Debt">Credit Card Debt</option>
          <option value="Vehicle Loan">Vehicle Loan</option>
        </select>

        <input name="outstandingAmount" type="number" placeholder="Outstanding Amount" value={formData.outstandingAmount} onChange={handleChange} />
        <input name="emi" type="number" placeholder="Monthly EMI" value={formData.emi} onChange={handleChange} />
        <input name="monthlyIncome" type="number" placeholder="Monthly Income" value={formData.monthlyIncome} onChange={handleChange} />
        <input name="overdueMonths" type="number" placeholder="Overdue Months" value={formData.overdueMonths} onChange={handleChange} />
      </div>

      <div className="button-row">
        <button onClick={onRun} disabled={loading}>
          {loading ? "Analyzing..." : "Run Analysis"}
        </button>
        <button className="clear-btn" onClick={onClear} disabled={loading}>
          Clear
        </button>
      </div>
    </div>
  );
}

export default LoanForm;