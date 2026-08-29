import { NavLink, Outlet } from "react-router-dom";
import {
  Activity,
  AlertTriangle,
  Database,
  Droplets,
  History,
  Info,
  LayoutDashboard,
  Leaf,
  Map,
  ShieldAlert,
  Sparkles,
  Sprout,
  Wheat,
} from "lucide-react";
import { useEffect, useState } from "react";
import { api, type ScenarioResponse } from "../services/api";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/crop-health", label: "Crop Health", icon: Sprout },
  { to: "/disease", label: "Disease Prediction", icon: ShieldAlert },
  { to: "/irrigation", label: "Irrigation Advisor", icon: Droplets },
  { to: "/yield", label: "Yield Prediction", icon: Wheat },
  { to: "/map", label: "Farm Map", icon: Map },
  { to: "/recommendations", label: "Recommendations", icon: Sparkles },
  { to: "/history", label: "History", icon: History },
  { to: "/data", label: "Data", icon: Database },
  { to: "/alerts", label: "Alerts", icon: AlertTriangle },
  { to: "/about", label: "About", icon: Info },
];

const workflow = [
  { label: "Condition", color: "bg-emerald-100 text-emerald-800" },
  { label: "Disease risk", color: "bg-rose-100 text-rose-800" },
  { label: "Irrigation", color: "bg-sky-100 text-sky-800" },
  { label: "Yield", color: "bg-amber-100 text-amber-800" },
  { label: "Action", color: "bg-violet-100 text-violet-800" },
];

export default function Layout() {
  const [scenario, setScenario] = useState<ScenarioResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.scenario().then(setScenario).catch((err) => setError(err.message));
  }, []);

  async function onScenario(next: string) {
    setBusy(true);
    setError(null);
    try {
      const updated = await api.setScenario(next);
      setScenario(updated);
      window.dispatchEvent(new Event("cropguard:refresh"));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not change scenario");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="flex min-h-screen text-slate-800">
      <aside className="flex w-60 shrink-0 flex-col border-r border-emerald-100 bg-white px-3 py-5">
        <div className="mb-8 flex items-center gap-3 px-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-600 text-white shadow-sm">
            <Leaf size={20} />
          </div>
          <div>
            <div className="text-[15px] font-semibold leading-none tracking-tight text-slate-900">
              AI CropGuard
            </div>
            <div className="mt-1 text-[11px] uppercase tracking-[0.14em] text-emerald-700">
              Decision support
            </div>
          </div>
        </div>
        <nav className="flex flex-1 flex-col gap-0.5">
          {links.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/"}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}
            >
              <link.icon size={16} />
              {link.label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-4 rounded-xl border border-emerald-100 bg-emerald-50 p-3 text-[11px] leading-relaxed text-emerald-800">
          Synthetic demonstration dataset · Telangana, India
        </div>
      </aside>
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-emerald-100 bg-white/90 px-6 py-3.5 backdrop-blur">
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <Activity size={16} className="text-emerald-600" />
            {workflow.map((step, i) => (
              <span key={step.label} className="flex items-center gap-2">
                {i > 0 && <span className="text-slate-300">→</span>}
                <span className={`workflow-chip ${step.color}`}>{step.label}</span>
              </span>
            ))}
          </div>
          <div className="flex items-center gap-3">
            <label className="text-[11px] font-semibold uppercase tracking-wider text-emerald-700">
              Demo scenario
            </label>
            <select
              className="w-56 border-emerald-200"
              disabled={busy || !scenario}
              value={scenario?.scenario || "normal"}
              onChange={(e) => void onScenario(e.target.value)}
            >
              {(scenario?.options || [{ id: "normal", label: "Normal Growing Season" }]).map((opt) => (
                <option key={opt.id} value={opt.id}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>
        </header>
        {error && (
          <div className="mx-6 mt-4 rounded-lg border border-rose-200 bg-rose-50 px-4 py-2 text-sm text-rose-800">
            {error}
          </div>
        )}
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
