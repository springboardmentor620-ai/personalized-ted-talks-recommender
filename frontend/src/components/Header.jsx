import { useState } from "react";
import {
  Bell,
  Settings,
  User,
  LogOut,
  ChevronDown,
  Brain
} from "lucide-react";

import "./Header.css";

function Header({ user, onLogout }) {
  const [showProfile, setShowProfile] = useState(false);

  const userName = user?.displayName || "TED AI User";
  const userEmail = user?.email || "";
  const firstLetter = userName.charAt(0).toUpperCase();

  return (
    <header className="ted-header">

      {/* LEFT SIDE - LOGO */}
      <div className="header-logo">
        <div className="logo-icon">
          <Brain size={25} />
        </div>

        <div>
          <h2>TED AI</h2>
          <span>Talk Recommendation System</span>
        </div>
      </div>

      {/* RIGHT SIDE - ICONS AND PROFILE */}
      <div className="header-right">

        {/* Notification */}
        <button
          className="header-icon-button"
          title="Notifications"
          onClick={() => alert("No new notifications")}
        >
          <Bell size={21} />
        </button>

        {/* Settings */}
        <button
          className="header-icon-button"
          title="Settings"
          onClick={() => alert("Settings coming soon")}
        >
          <Settings size={21} />
        </button>

        {/* Profile */}
        <div className="profile-wrapper">

          <button
            className="profile-button"
            onClick={() => setShowProfile(!showProfile)}
          >
            <div className="profile-avatar">
              {user?.photoURL ? (
                <img src={user.photoURL} alt="Profile" />
              ) : (
                firstLetter
              )}
            </div>

            <div className="profile-info">
              <strong>{userName}</strong>
              <span>{userEmail}</span>
            </div>

            <ChevronDown size={17} />
          </button>

          {/* Profile Dropdown */}
          {showProfile && (
            <div className="profile-dropdown">

              <div className="dropdown-user-info">
                <div className="dropdown-avatar">
                  {firstLetter}
                </div>

                <div>
                  <strong>{userName}</strong>
                  <span>{userEmail}</span>
                </div>
              </div>

              <hr />

              <button
                className="dropdown-item"
                onClick={() => setShowProfile(false)}
              >
                <User size={18} />
                My Profile
              </button>

              <button
                className="dropdown-item logout-item"
                onClick={onLogout}
              >
                <LogOut size={18} />
                Logout
              </button>

            </div>
          )}

        </div>
      </div>
    </header>
  );
}

export default Header;