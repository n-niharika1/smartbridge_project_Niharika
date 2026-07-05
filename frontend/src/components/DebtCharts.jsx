import Plot from "react-plotly.js";

// Shared dark theme for all charts (visual only — data is unchanged).
const darkLayout = {
  paper_bgcolor: "rgba(0,0,0,0)",
  plot_bgcolor: "rgba(0,0,0,0)",
  font: { color: "#aab3c5", family: "Inter, sans-serif", size: 13 },
  height: 340,
  margin: { t: 54, l: 54, r: 24, b: 54 },
  xaxis: { gridcolor: "rgba(255,255,255,0.06)", zerolinecolor: "rgba(255,255,255,0.1)" },
  yaxis: { gridcolor: "rgba(255,255,255,0.06)", zerolinecolor: "rgba(255,255,255,0.1)" },
  legend: { orientation: "h", y: -0.2 },
  hoverlabel: { bgcolor: "#131a2b", bordercolor: "#2563eb", font: { color: "#f4f6fb" } },
};

const config = { responsive: true, displayModeBar: false };

function DebtCharts({ result, formData }) {
  if (!result) return null;

  const income = Number(formData.monthlyIncome);
  const emi = Number(formData.emi);
  const outstanding = Number(formData.outstandingAmount);
  const settlement = Number(result.settlementAmount);

  return (
    <div className="charts-section">
      <h2>Financial Analytics</h2>

      <div className="charts-grid">
        <div className="chart-card">
          <Plot
            data={[
              {
                x: ["Monthly Income", "Monthly EMI"],
                y: [income, emi],
                type: "bar",
                marker: {
                  color: ["#3b82f6", "#8b5cf6"],
                  line: { width: 0 },
                },
                hovertemplate: "%{x}: ₹%{y:,.0f}<extra></extra>",
              },
            ]}
            layout={{ ...darkLayout, title: { text: "Income vs EMI", font: { color: "#f4f6fb", size: 16 } } }}
            config={config}
            style={{ width: "100%" }}
            useResizeHandler
          />
        </div>

        <div className="chart-card">
          <Plot
            data={[
              {
                labels: ["Recommended Settlement", "Remaining Amount"],
                values: [settlement, Math.max(outstanding - settlement, 0)],
                type: "pie",
                hole: 0.58,
                marker: { colors: ["#10b981", "#1f2937"], line: { color: "rgba(0,0,0,0)", width: 0 } },
                textfont: { color: "#f4f6fb" },
                hovertemplate: "%{label}: ₹%{value:,.0f}<extra></extra>",
              },
            ]}
            layout={{ ...darkLayout, title: { text: "Settlement Distribution", font: { color: "#f4f6fb", size: 16 } } }}
            config={config}
            style={{ width: "100%" }}
            useResizeHandler
          />
        </div>
      </div>
    </div>
  );
}

export default DebtCharts;
