import { type FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { login } from "../services/api";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";

export const LoginPage = () => {
  const navigate = useNavigate();
  const setSession = useAuthStore((s) => s.setSession);
  const resetTracking = useTrackingStore((s) => s.reset);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    try {
      const data = await login({ email, password });
      resetTracking();
      setSession(data.access_token, data.user, data.vehicles);
      navigate("/");
    } catch {
      setError("Invalid login credentials");
    }
  };

  return (
    <div className="relative min-h-screen bg-gradient-to-br from-slate-100 via-blue-50 to-indigo-100 px-4 py-12 dark:from-slate-950 dark:via-slate-900 dark:to-indigo-950">
      <div className="mx-auto mt-14 max-w-md rounded-2xl border border-white/40 bg-white/90 p-7 shadow-2xl backdrop-blur dark:border-slate-700 dark:bg-slate-900/90">
        <h1 className="text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">Welcome Back</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-300">Login to your vehicle tracking dashboard</p>
        <form onSubmit={onSubmit} className="mt-6 space-y-3">
          <input
            className="w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 focus:border-blue-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter email or username"
          />
          <input
            className="w-full rounded-lg border border-slate-300 bg-white p-2.5 text-slate-900 focus:border-blue-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter password"
            type="password"
          />
          {error && <p className="text-sm text-red-500">{error}</p>}
          <button className="w-full rounded-lg bg-blue-600 py-2.5 font-medium text-white transition hover:bg-blue-700">Login</button>
        </form>
        <p className="mt-4 text-sm text-slate-700 dark:text-slate-300">
          New here?{" "}
          <Link to="/signup" className="font-semibold text-blue-600 dark:text-blue-400">
            Create account
          </Link>
        </p>
      </div>
      <div className="pointer-events-none fixed bottom-4 left-4">
        <p className="text-sm font-semibold text-slate-700 dark:text-slate-200">
          Designed by{" "}
          <span className="bg-gradient-to-r from-blue-600 via-purple-600 to-pink-600 bg-clip-text text-lg font-extrabold tracking-widest text-transparent">
            GH
          </span>
        </p>
      </div>
    </div>
  );
};
