import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../API/client";

export default function IncidentDetails() {
  const { id } = useParams();
  const [incident, setIncident] = useState(null);
  const [severity, setSeverity] = useState(null);
  const [summary, setSummary] = useState("");
  const [loadingSummary, setLoadingSummary] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    api
      .get(`/incidents/${id}`)
      .then((res) => {
        if (!mounted) return;
        setIncident(res.data);
        return api.get(`/incidents/${id}/severity`);
      })
      .then((res) => {
        if (mounted && res) setSeverity(res.data);
      })
      .catch(() => mounted && setError("Could not load incident details"));
    return () => {
      mounted = false;
    };
  }, [id]);

  const loadSummary = async () => {
    setLoadingSummary(true);
    try {
      const res = await api.post(`/ai/summarize/${id}`);
      setSummary(res.data.summary || "No summary available.");
    } catch {
      setSummary("AI summary is temporarily unavailable.");
    } finally {
      setLoadingSummary(false);
    }
  };

  if (error) {
    return (
      <div className="container">
        <div className="error">{error}</div>
        <Link to="/dashboard">← Back to dashboard</Link>
      </div>
    );
  }

  if (!incident) {
    return (
      <div className="container">
        <div className="spinner" />
        <div className="loading-text">Loading incident...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <Link to="/dashboard" style={{ fontSize: 14 }}>
        ← Back to dashboard
      </Link>

      <h1 className="page-title" style={{ marginTop: 12 }}>
        {incident.title}
      </h1>

      <p className="page-subtitle">
        {incident.disaster_type} · {incident.country || "Unknown location"}
      </p>

      <div className="grid grid-3" style={{ marginBottom: 20 }}>
        <div className="card stat-card">
          <div className="stat-label">Event Date</div>
          <div style={{ fontWeight: 700, color: "var(--navy)" }}>
            {incident.event_date ? new Date(incident.event_date).toLocaleString() : "Unknown"}
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-label">Location</div>
          <div style={{ fontWeight: 700, color: "var(--navy)" }}>
            {incident.latitude.toFixed(3)}, {incident.longitude.toFixed(3)}
          </div>
        </div>
        <div className="card stat-card">
          <div className="stat-label">Reported Severity</div>
          <div style={{ fontWeight: 700 }}>
            <span className={`badge badge-${incident.severity_label || "low"}`}>
              {incident.severity_label || "unknown"}
            </span>
          </div>
        </div>
      </div>

      <div className="grid grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Description</h3>
          <p style={{ lineHeight: 1.6, color: "var(--text)" }}>
            {incident.description || "No description provided by the source."}
          </p>
          {incident.source_url && (
            <p style={{ marginTop: 12 }}>
              <strong>Original source: </strong>
              <a href={incident.source_url} target="_blank" rel="noreferrer">
                {incident.source_url}
              </a>
            </p>
          )}
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>
            Transparent Severity Assessment
          </h3>
          {!severity ? (
            <p className="page-subtitle">Loading assessment...</p>
          ) : (
            <>
              <div style={{ fontSize: 28, fontWeight: 800, color: "var(--navy)" }}>
                {severity.score}{" "}
                <span className={`badge badge-${severity.label}`}>{severity.label}</span>
              </div>
              <ul style={{ paddingLeft: 18, marginTop: 12, fontSize: 14 }}>
                {severity.factors.map((f, i) => (
                  <li key={i} style={{ marginBottom: 6 }}>
                    <strong>{f.factor}</strong>: {String(f.value)} → +{f.points} pts
                  </li>
                ))}
              </ul>
              <p style={{ fontSize: 12, color: "var(--muted)", marginTop: 10 }}>
                {severity.disclaimer}
              </p>
            </>
          )}
        </div>
      </div>

      <div className="card">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <h3 style={{ margin: 0, color: "var(--navy)" }}>AI Summary</h3>
          <button className="btn btn-sm" onClick={loadSummary} disabled={loadingSummary}>
            {loadingSummary ? "Generating..." : summary ? "Regenerate" : "Generate Summary"}
          </button>
        </div>
        <div style={{ marginTop: 12 }}>
          {loadingSummary ? (
            <div className="loading-text">Asking Gemini for a summary...</div>
          ) : summary ? (
            <div style={{ whiteSpace: "pre-wrap", lineHeight: 1.6 }}>{summary}</div>
          ) : (
            <p className="page-subtitle">
              Click “Generate Summary” to get a source-grounded AI summary for this incident.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}