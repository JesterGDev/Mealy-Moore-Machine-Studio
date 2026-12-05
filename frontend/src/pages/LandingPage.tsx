import { useEffect, useState } from "react";
import { FsmCanvasPreview } from "../components/FsmCanvasPreview";
import { checkHealth, getApiBaseUrl } from "../services/api";
import type { HealthResponse } from "../types/fsm";

const PLANNED_CAPABILITIES = [
  {
    title: "Visual FSM Editor",
    status: "Setup",
    owner: "Rubab Naz",
    detail: "Create/edit Mealy & Moore states, transitions, and save/load shared JSON.",
  },
  {
    title: "FSM Core & Transformations",
    status: "Planned",
    owner: "Minahil Saeed",
    detail: "Validation, simulation, Mealy/Moore conversion, minimization, and composition.",
  },
  {
    title: "Code Generation & Runtime",
    status: "Planned",
    owner: "Dawar Shaheer",
    detail: "Switch-based & table-based C, Python generation, and desktop C test harness.",
  },
  {
    title: "Conformance & Mutation Testing",
    status: "Planned",
    owner: "Talha Khan",
    detail: "W-method, Wp-method, seeded random suites, and 50 distinct mutants.",
  },
  {
    title: "Controller Examples & Evaluation",
    status: "Planned",
    owner: "Qadeer",
    detail: "Six controller examples, expected traces, and empirical evaluation data.",
  },
];

export function LandingPage() {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const loadHealth = async () => {
    setLoading(true);
    setHealthError(null);
    try {
      const data = await checkHealth();
      setHealth(data);
    } catch (err) {
      setHealth(null);
      setHealthError(err instanceof Error ? err.message : "Failed to reach backend API.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadHealth();
  }, []);

  return (
    <main className="page">
      <header className="hero">
        <span className="badge">Theory of Automata Project — Initial Setup</span>
        <h1>Mealy/Moore Machine Studio</h1>
        <p className="subtitle">
          A visual Mealy and Moore finite-state machine design studio with simulation,
          minimization, code generation, and conformance testing.
        </p>
      </header>

      <section className="card">
        <div className="card-header">
          <div>
            <h2>Backend Connection</h2>
            <p className="muted">
              Configured API URL: <code>{getApiBaseUrl()}</code>
            </p>
          </div>
          <button type="button" onClick={() => void loadHealth()} disabled={loading}>
            {loading ? "Checking..." : "Check /api/health"}
          </button>
        </div>

        {health && (
          <p className="status status-ok">
            Connected to <strong>{health.service}</strong> (v{health.version}) — status:{" "}
            <code>{health.status}</code>
          </p>
        )}

        {healthError && (
          <p className="status status-warn">
            Backend not reachable ({healthError}). Start FastAPI with{" "}
            <code>uvicorn app.main:app --reload</code> inside <code>backend/</code>.
          </p>
        )}
      </section>

      <section className="card">
        <h2>Starter React Flow Canvas Preview</h2>
        <p className="muted">
          Minimal <code>@xyflow/react</code> preview showing two states from the sample Mealy
          vending machine. Interactive editing will be built in <code>frontend/src/</code>.
        </p>
        <FsmCanvasPreview />
      </section>

      <section className="card">
        <h2>Planned Modules &amp; Team Ownership</h2>
        <div className="grid">
          {PLANNED_CAPABILITIES.map((item) => (
            <article key={item.title} className="module-card">
              <div className="module-top">
                <h3>{item.title}</h3>
                <span className="pill">{item.status}</span>
              </div>
              <p className="muted">{item.detail}</p>
              <p className="owner">Owner: {item.owner}</p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
