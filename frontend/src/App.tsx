
import { useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";

import Dashboard from "./pages/Dashboard";
import Payments from "./pages/Payments";
import Approvals from "./pages/Approvals";
import Activity from "./pages/Activity";
import Login from "./pages/Login";
import Assistant from "./pages/Assistant";
import { getCurrentUser, logout, type AuthUser } from "./services/api";

function App() {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [checkingSession, setCheckingSession] = useState(true);
  const [sessionError, setSessionError] = useState("");

  useEffect(() => {
    let active = true;

    getCurrentUser()
      .then((currentUser) => {
        if (active) {
          setUser(currentUser);
        }
      })
      .catch((err) => {
        if (active) {
          setSessionError(
            err instanceof Error ? err.message : "Could not verify session"
          );
        }
      })
      .finally(() => {
        if (active) {
          setCheckingSession(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  async function handleLogout() {
    try {
      await logout();
      setUser(null);
      setSessionError("");
    } catch (err) {
      setSessionError(
        err instanceof Error ? err.message : "Could not sign out"
      );
    }
  }

  if (checkingSession) {
    return (
      <div className="p-8 text-slate-500" role="status">
        Checking your session...
      </div>
    );
  }

  if (sessionError) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4 p-6 text-center">
        <p className="text-red-700">{sessionError}</p>
        <button
          onClick={() => window.location.reload()}
          className="rounded-xl bg-slate-900 px-5 py-2.5 font-medium text-white"
        >
          Retry
        </button>
      </main>
    );
  }

  if (!user) {
    return <Login />;
  }

  return (
    <BrowserRouter>
      <div className="flex min-h-screen bg-slate-50">
        <Sidebar />

        <main className="flex-1 min-w-0">
          <Header userName={user.name} onLogout={() => void handleLogout()} />

          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/payments" element={<Payments />} />
            <Route path="/approvals" element={<Approvals />} />
            <Route path="/activity" element={<Activity />} />
            <Route path="/assistant" element={<Assistant />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
