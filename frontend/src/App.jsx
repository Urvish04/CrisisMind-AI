import { Routes, Route, Navigate, Link, useLocation } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import ProtectedRoute from "./context/ProtectedRoute";
import Login from "./Pages/Login";
import Register from "./Pages/Register";
import Dashboard from "./Pages/Dashboard";
import MapView from "./Pages/MapView";
import IncidentDetails from "./Pages/IncidentDetails";
import AIAssistant from "./Pages/AIAssistant";
import IncidentExplorer from "./Pages/IncidentExplorer";

function Placeholder({ title }) {
  return (
    <div className="container">
      <h1 className="page-title">{title}</h1>
      <p className="page-subtitle">This screen will be built in the next step.</p>
    </div>
  );
}

function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const linkClass = (path) => (location.pathname === path ? "active" : "");

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <span className="dot" />
        CrisisMind AI
      </div>
      <div className="navbar-links">
        <Link to="/dashboard" className={linkClass("/dashboard")}>Dashboard</Link>
        <Link to="/explorer" className={linkClass("/explorer")}>Explorer</Link>
        <Link to="/map" className={linkClass("/map")}>Map</Link>
        <Link to="/assistant" className={linkClass("/assistant")}>AI Assistant</Link>
        <Link to="/profile" className={linkClass("/profile")}>Profile</Link>
        {user && (
          <button className="btn btn-sm btn-ghost" onClick={logout}>
            Logout
          </button>
        )}
      </div>
    </nav>
  );
}

export default function App() {
  const { user } = useAuth();

  return (
    <>
      {user && <Navbar />}
      <Routes>
        <Route path="/" element={<Navigate to={user ? "/dashboard" : "/login"} replace />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />
        <Route
          path="/explorer"
          element={
            <ProtectedRoute>
              <IncidentExplorer />
            </ProtectedRoute>
          }
        />
        <Route
          path="/map"
          element={
            <ProtectedRoute>
              <MapView />
            </ProtectedRoute>
          }
        />
        <Route
          path="/incidents/:id"
          element={
            <ProtectedRoute>
              <IncidentDetails />
            </ProtectedRoute>
          }
        />
        <Route
          path="/assistant"
          element={
            <ProtectedRoute>
              <AIAssistant />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Placeholder title="User Profile" />
            </ProtectedRoute>
          }
        />
      </Routes>
    </>
  );
}