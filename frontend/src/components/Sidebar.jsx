import { NavLink, useNavigate } from "react-router-dom";

function Sidebar() {
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-circle">💳</div>
        <h2>FinRelief AI</h2>
      </div>

      <nav>
        <NavLink to="/dashboard">🏠 Dashboard</NavLink>
        <NavLink to="/settlement">📊 Settlement Predictor</NavLink>
        <NavLink to="/negotiation-email">📧 Negotiation Email</NavLink>
        <NavLink to="/rights">⚖️ Know Your Rights</NavLink>
        <NavLink to="/history">🕒 History</NavLink>
      </nav>

      <button onClick={handleLogout}>Logout</button>
    </aside>
  );
}

export default Sidebar;