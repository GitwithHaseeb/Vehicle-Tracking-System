import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuthStore } from "../store/useAuthStore";
import { useTrackingStore } from "../store/useTrackingStore";

const links = [
  { to: "/", label: "Live Tracking" },
  { to: "/trips", label: "Trips History" },
  { to: "/analytics", label: "Analytics" },
  { to: "/alerts", label: "Alerts" },
  { to: "/settings", label: "Settings" }
];

type Props = {
  darkMode: boolean;
  onToggleDarkMode: () => void;
};

export const Layout = ({ darkMode, onToggleDarkMode }: Props) => {
  const unresolved = useTrackingStore((s) => s.alerts.filter((a) => !a.resolved).length);
  const resetTracking = useTrackingStore((s) => s.reset);
  const user = useAuthStore((s) => s.user);
  const myCars = useAuthStore((s) => s.vehicles);
  const logout = useAuthStore((s) => s.logout);

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900 dark:bg-slate-900 dark:text-slate-100">
      <header className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur dark:border-slate-700 dark:bg-slate-900/90">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3">
          <Link to="/" className="text-xl font-extrabold">Vehicle Tracking</Link>
          <nav className="hidden items-center gap-3 md:flex">
            <NavLink to="/" end className="rounded px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800">Home</NavLink>
            <NavLink to="/trips" className="rounded px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800">Trips</NavLink>
            <NavLink to="/analytics" className="rounded px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800">Analytics</NavLink>
            <NavLink to="/alerts" className="rounded px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800">Alerts</NavLink>
            <NavLink to="/settings" className="rounded px-3 py-1.5 text-sm font-medium hover:bg-slate-100 dark:hover:bg-slate-800">Settings</NavLink>
          </nav>
          <div className="text-sm text-slate-600 dark:text-slate-300">Menu | Car Options: {myCars.length}</div>
        </div>
      </header>
      <div className="mx-auto flex max-w-7xl gap-4 p-4">
        <aside className="w-64 rounded-xl bg-white p-4 shadow dark:bg-slate-800">
          <Link to="/" className="block text-xl font-bold">
            Vehicle Tracking
          </Link>
          <p className="mt-2 text-sm text-slate-500">{user?.full_name}</p>
          <nav className="mt-5 space-y-1">
            {links.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.to === "/"}
                className={({ isActive }) =>
                  `block rounded-lg px-3 py-2 ${isActive ? "bg-blue-600 text-white" : "hover:bg-slate-200 dark:hover:bg-slate-700"}`
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>
          <div className="mt-5 rounded-lg bg-slate-100 p-3 text-sm dark:bg-slate-700">
            <p className="font-semibold">Alert badge</p>
            <p>{unresolved} active</p>
          </div>
          <button onClick={onToggleDarkMode} className="mt-5 w-full rounded-lg bg-slate-900 px-4 py-2 text-white dark:bg-slate-200 dark:text-slate-900">
            {darkMode ? "Light mode" : "Dark mode"}
          </button>
          <button
            onClick={() => {
              resetTracking();
              logout();
            }}
            className="mt-2 w-full rounded-lg bg-red-600 px-4 py-2 text-white"
          >
            Logout
          </button>
        </aside>
        <main className="flex-1 rounded-xl bg-white p-4 shadow dark:bg-slate-800">
          <Outlet />
        </main>
      </div>
      <footer className="mt-3 border-t border-slate-200 bg-white py-3 text-center text-sm text-slate-600 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-300">
        Designed by <span className="font-bold tracking-wider text-blue-600">GH</span> | Vehicle Tracking System
      </footer>
    </div>
  );
};
