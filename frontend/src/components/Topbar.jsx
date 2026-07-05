import { useState } from "react";
import { useNavigate } from "react-router-dom";

function Topbar({ title }) {
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const navigate = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <div className="topbar">
      <div>
        <h2>{title}</h2>
        <p>AI-powered debt recovery workspace</p>
      </div>

      <div className="topbar-actions">
        <div className="notification-wrapper">
          <button
            className="notification-btn"
            onClick={() => setShowNotifications(!showNotifications)}
          >
            🔔
          </button>

          {showNotifications && (
            <div className="notification-panel">
              <h3>Notifications</h3>

              <div className="notification-item">
                <span>✅</span>
                <div>
                  <p>Analysis Completed</p>
                  <small>Just now</small>
                </div>
              </div>

              <div className="notification-item">
                <span>🤖</span>
                <div>
                  <p>AI Recommendation Ready</p>
                  <small>2 min ago</small>
                </div>
              </div>

              <div className="notification-item">
                <span>📧</span>
                <div>
                  <p>Negotiation Letter Generated</p>
                  <small>5 min ago</small>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="profile-wrapper">
          <div
            className="profile-box"
            onClick={() => setShowProfile(!showProfile)}
          >
            <span className="avatar">N</span>
            <div>
              <strong>Nanda Gopal</strong>
              <small>Borrower</small>
            </div>
          </div>

          {showProfile && (
            <div className="profile-dropdown">
              <p>👤 My Profile</p>
              <p>📄 Account Details</p>
              <p>⚙️ Settings</p>
              <button onClick={handleLogout}>🚪 Logout</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default Topbar;