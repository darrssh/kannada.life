import { useEffect, useState } from "react";
import { api } from "./api.js";

const STATUSES = ["published", "review", "approved", "draft", "update_required", "scheduled"];

export default function App() {
  const [status, setStatus] = useState("published");
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError("");
    api
      .translations(`?status=${status}`)
      .then((data) => {
        if (!alive) return;
        setRows(Array.isArray(data) ? data : data.results || []);
        setLoading(false);
      })
      .catch((e) => {
        if (!alive) return;
        setError(`Could not load API (${e.message}). Run Django on :8000 and log in at /studio/login/ for staff queues.`);
        setLoading(false);
      });
    return () => { alive = false; };
  }, [status]);

  return (
    <div className="wrap">
      <header>
        <h1>Editorial Studio</h1>
        <p>kannada.life · Research → Draft → Translation → Review → Approve → Publish</p>
        <p className="muted">
          This React dashboard is read/queue-oriented. Approve / request-changes / publish actions live in the
          Django studio at <a href="/studio/">/studio/</a> (per-language approval, audited).
        </p>
      </header>

      <div className="tabs">
        {STATUSES.map((s) => (
          <button key={s} className={s === status ? "active" : ""} onClick={() => setStatus(s)}>
            {s.replace("_", " ")}
          </button>
        ))}
      </div>

      {loading && <p>Loading…</p>}
      {error && <p className="error">{error}</p>}

      {!loading && !error && (
        <table>
          <thead>
            <tr><th>Title</th><th>Lang</th><th>Category</th><th>Status</th><th>Last date</th><th>Updated</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.title}</td>
                <td>{r.language.toUpperCase()}</td>
                <td>{r.category || "—"}</td>
                <td><span className="pill">{r.status}</span></td>
                <td>{r.job_last_date || "—"}</td>
                <td>{r.updated_at ? new Date(r.updated_at).toLocaleDateString() : "—"}</td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr><td colSpan="6">No translations in this state.</td></tr>
            )}
          </tbody>
        </table>
      )}
    </div>
  );
}
