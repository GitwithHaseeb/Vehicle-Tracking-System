import { useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { fetchMe } from "./services/api";
import { useAuthStore } from "./store/useAuthStore";
import { Layout } from "./components/Layout";
import { useTrackingWebSocket } from "./hooks/useTrackingWebSocket";
import { AlertsPage } from "./pages/AlertsPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { LiveTrackingPage } from "./pages/LiveTrackingPage";
import { LoginPage } from "./pages/LoginPage";
import { SettingsPage } from "./pages/SettingsPage";
import { SignupPage } from "./pages/SignupPage";
import { TripsHistoryPage } from "./pages/TripsHistoryPage";

const THEME_KEY = "vehicle-tracking-theme";

function App() {
  const [darkMode, setDarkMode] = useState(() => localStorage.getItem(THEME_KEY) === "dark");
  const token = useAuthStore((s) => s.token);
  const user = useAuthStore((s) => s.user);
  const setSession = useAuthStore((s) => s.setSession);
  const logout = useAuthStore((s) => s.logout);
  useTrackingWebSocket();

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
    localStorage.setItem(THEME_KEY, darkMode ? "dark" : "light");
  }, [darkMode]);

  useEffect(() => {
    if (!token || user) return;
    fetchMe()
      .then((data) => setSession(data.access_token, data.user, data.vehicles))
      .catch(() => logout());
  }, [logout, setSession, token, user]);

  return (
    <Routes>
      <Route path="/login" element={token ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route path="/signup" element={token ? <Navigate to="/" replace /> : <SignupPage />} />
      <Route
        path="/"
        element={
          token ? (
            <Layout darkMode={darkMode} onToggleDarkMode={() => setDarkMode((prev) => !prev)} />
          ) : (
            <Navigate to="/login" replace />
          )
        }
      >
        <Route index element={<LiveTrackingPage />} />
        <Route path="trips" element={<TripsHistoryPage />} />
        <Route path="analytics" element={<AnalyticsPage />} />
        <Route path="alerts" element={<AlertsPage />} />
        <Route path="settings" element={<SettingsPage />} />
      </Route>
      <Route path="*" element={<Navigate to={token ? "/" : "/login"} replace />} />
    </Routes>
  );
}

export default App;
