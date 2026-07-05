import { Link } from "react-router-dom";

const stats = [
  { value: "40–75%", label: "Typical settlement range" },
  { value: "AI", label: "Powered negotiation" },
  { value: "< 1s", label: "Analysis response" },
  { value: "100%", label: "Free to start" },
];

const features = [
  { icon: "📊", title: "Settlement Prediction", desc: "Data-driven settlement percentages and risk scoring for every loan, based on your real financial profile." },
  { icon: "🤖", title: "AI Negotiation", desc: "Gemini-powered, lender-specific negotiation letters and strategies generated in seconds." },
  { icon: "💡", title: "Financial Health", desc: "EMI-to-income, debt-to-income, monthly surplus and stress-level insights at a glance." },
  { icon: "📈", title: "Debt Timeline", desc: "Month-by-month repayment simulation so you know exactly when you'll be debt-free." },
  { icon: "⚖️", title: "Know Your Rights", desc: "Understand borrower rights and protections before you negotiate any settlement." },
  { icon: "🔒", title: "Secure by Design", desc: "JWT-authenticated sessions and privacy-first handling of your financial data." },
];

const steps = [
  { n: "1", title: "Add your loans", desc: "Enter your loan details and financial profile in a clean, guided form." },
  { n: "2", title: "Get AI analysis", desc: "Instantly receive settlement predictions, risk scores and health metrics." },
  { n: "3", title: "Negotiate & recover", desc: "Generate professional negotiation letters and track your recovery journey." },
];

const trust = ["🏦 Banks", "💳 NBFCs", "📑 Credit Cards", "🚗 Auto Loans", "🏠 Home Loans", "🎓 Education"];

const testimonials = [
  { quote: "FinRelief AI turned a stressful debt situation into a clear, actionable plan. The negotiation letter was better than anything I could have written.", name: "A. Sharma", role: "Small Business Owner" },
  { quote: "The settlement predictor gave me realistic numbers and the confidence to negotiate. I settled at 55%.", name: "R. Nair", role: "Freelance Designer" },
  { quote: "Finally a fintech tool that feels premium and actually explains my finances in plain language.", name: "M. Iqbal", role: "Software Engineer" },
];

const faqs = [
  { q: "Is FinRelief AI free to use?", a: "Yes — you can register and run full financial analysis, settlement prediction and AI negotiation at no cost." },
  { q: "How does the AI generate negotiation letters?", a: "It uses Google Gemini grounded in your real financial profile, with a rule-based fallback engine so it always works." },
  { q: "Is my financial data secure?", a: "Sessions are protected with JWT authentication and your data is handled privately — nothing is shared with third parties." },
  { q: "What kinds of loans are supported?", a: "Personal, home, education, vehicle and credit-card debt — with per-loan settlement and priority analysis." },
];

function Home() {
  return (
    <div className="landing-page" id="top">
      <header className="landing-nav">
        <h2>FinRelief AI</h2>
        <div>
          <Link to="/login">Login</Link>
          <Link to="/register" className="landing-btn">Get Started</Link>
        </div>
      </header>

      <section className="landing-hero">
        <div>
          <span className="badge">✨ AI-Powered Debt Recovery</span>
          <h1>
            Recover Smarter.
            <br />
            <span className="gradient-text">Negotiate Better.</span>
          </h1>
          <p>
            FinRelief AI helps borrowers analyze debt stress, predict settlement
            options, generate professional negotiation letters, and track financial
            recovery — through one intelligent, beautifully simple dashboard.
          </p>
          <div className="landing-actions">
            <Link to="/register" className="primary-action">Start Free Analysis →</Link>
            <Link to="/login" className="secondary-action">Login to Dashboard</Link>
          </div>
        </div>

        <div className="landing-card">
          <h3>AI Settlement Preview</h3>
          <div className="preview-row"><span>Debt Stress</span><strong>Medium</strong></div>
          <div className="preview-row"><span>Settlement Prediction</span><strong>60%</strong></div>
          <div className="preview-row"><span>AI Confidence</span><strong>95%</strong></div>
          <div className="preview-status">🟢 AI Engine Online</div>
        </div>
      </section>

      <div className="stats-strip">
        {stats.map((s) => (
          <div className="stat-card" key={s.label}>
            <div className="stat-value">{s.value}</div>
            <div className="stat-label">{s.label}</div>
          </div>
        ))}
      </div>

      <section className="landing-section">
        <div className="section-head">
          <span className="badge">Capabilities</span>
          <h2>Everything you need to recover</h2>
          <p>A complete, AI-powered toolkit for analyzing, negotiating and resolving debt.</p>
        </div>
        <div className="feature-grid">
          {features.map((f) => (
            <div className="feature-card" key={f.title}>
              <div className="feat-icon">{f.icon}</div>
              <h3>{f.title}</h3>
              <p>{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="landing-section">
        <div className="section-head">
          <span className="badge">How it works</span>
          <h2>Three steps to debt relief</h2>
          <p>From loan entry to a signed settlement — guided every step of the way.</p>
        </div>
        <div className="steps-grid">
          {steps.map((s) => (
            <div className="step-card" key={s.n}>
              <div className="step-num">{s.n}</div>
              <h3>{s.title}</h3>
              <p>{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="landing-section">
        <div className="section-head">
          <span className="badge">Trusted across lending</span>
          <h2>Built for every kind of debt</h2>
        </div>
        <div className="trust-grid">
          {trust.map((t) => (
            <div className="trust-item" key={t}>{t}</div>
          ))}
        </div>
      </section>

      <section className="landing-section">
        <div className="section-head">
          <span className="badge">Loved by borrowers</span>
          <h2>Results people trust</h2>
        </div>
        <div className="testimonial-grid">
          {testimonials.map((t) => (
            <div className="testimonial-card" key={t.name}>
              <p>“{t.quote}”</p>
              <div className="testimonial-meta">
                <span className="avatar">{t.name.charAt(0)}</span>
                <div>
                  <strong>{t.name}</strong>
                  <small>{t.role}</small>
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="landing-section">
        <div className="section-head">
          <span className="badge">FAQ</span>
          <h2>Questions, answered</h2>
        </div>
        <div className="faq-list">
          {faqs.map((f) => (
            <details className="faq-item" key={f.q}>
              <summary>{f.q}</summary>
              <p>{f.a}</p>
            </details>
          ))}
        </div>
      </section>

      <section className="cta-band">
        <h2>Take control of your financial future</h2>
        <p>Start your free AI-powered debt analysis in under a minute.</p>
        <Link to="/register" className="secondary-action">Get Started Free →</Link>
      </section>

      <footer className="landing-footer">
        <div>
          <strong>FinRelief AI</strong>
          <div style={{ marginTop: 6 }}>AI-Powered Debt Relief &amp; Financial Recovery</div>
        </div>
        <div className="foot-links">
          <Link to="/login">Login</Link>
          <Link to="/register">Register</Link>
          <a href="#top">Back to top</a>
        </div>
      </footer>
    </div>
  );
}

export default Home;
