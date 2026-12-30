import { Show, UserButton } from "@clerk/react";
import { Link, Navigate, Route, Routes, useLocation } from "react-router-dom";
import AuthEntryButton from "./components/AuthEntryButton";
import ProtectedRoute from "./components/ProtectedRoute";
import AuthPage from "./pages/AuthPage";
import ChatPage from "./pages/ChatPage";
import DashboardPage from "./pages/DashboardPage";
import EmergencyPage from "./pages/EmergencyPage";
import InsightsPage from "./pages/InsightsPage";
import JournalPage from "./pages/JournalPage";
import LandingPage from "./pages/LandingPage";
import SsoCallbackPage from "./pages/SsoCallbackPage";

function TopNav() {
  const location = useLocation();

  return (
    <header className="top-nav">
      <Link to="/" className="brand-mark">
        Sanctuary V2
      </Link>
      <nav>
        <Link to="/dashboard" className={location.pathname.startsWith("/dashboard") ? "active" : ""}>
          Dashboard
        </Link>
        <Link to="/chat" className={location.pathname.startsWith("/chat") ? "active" : ""}>
          Chat
        </Link>
        <Link to="/journal" className={location.pathname.startsWith("/journal") ? "active" : ""}>
          Journal
        </Link>
        <Link to="/insights" className={location.pathname.startsWith("/insights") ? "active" : ""}>
          Insights
        </Link>
        <Link to="/emergency" className={location.pathname.startsWith("/emergency") ? "active" : ""}>
          Emergency
        </Link>
      </nav>
      <div className="nav-right">
        <Show when="signed-out">
          <AuthEntryButton className="ghost-btn" />
        </Show>
        <Show when="signed-in">
          <UserButton />
        </Show>
      </div>
    </header>
  );
}

export default function App() {
  return (
    <div className="app-shell">
      <TopNav />
      <main className="page-shell">
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/sso-callback" element={<SsoCallbackPage />} />
          <Route path="/emergency" element={<EmergencyPage />} />
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <DashboardPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/chat"
            element={
              <ProtectedRoute>
                <ChatPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/journal"
            element={
              <ProtectedRoute>
                <JournalPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/insights"
            element={
              <ProtectedRoute>
                <InsightsPage />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
