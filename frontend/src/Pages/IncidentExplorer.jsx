import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../API/client";

const CATEGORIES = ["", "earthquake", "flood", "storm", "wildfire", "other"];

export default function IncidentExplorer() {
  const [incidents, setIncidents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [filters, setFilters] = useState({
    q: "",
    disaster_type: "",
    country: "",
    start_date: "",
    end_date: "",
    min_severity: "",
    max_severity: "",
    page: 1,
    limit: 20,
  });

  const fetchIncidents = async (f = filters) => {
    setLoading(true);
    setError("");
    try {
      const params = {};
      Object.entries(f).forEach(([k, v]) => {
        if (v !== "" && v !== null && v !== undefined) params[k] = v;
      });
      const res = await api.get("/incidents", { params });
      setIncidents(res.data);
    } catch {
      setError("Could not load incidents");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleChange = (key) => (e) => {
    const value = e.target.value;
    setFilters((prev) => ({ ...prev, [key]: value, page: 1 }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    fetchIncidents();
  };

  const handleReset = () => {
    const reset = {
      q: "",
      disaster_type: "",
      country: "",
      start_date: "",
      end_date: "",
      min_severity: "",
      max_severity: "",
      page: 1,
      limit: 20,
    };
    setFilters(reset);
    fetchIncidents(reset);
  };

  return (
    <div className="container">
      <h1 className="page-title">Incident Explorer</h1>
      <p className="page-subtitle">
        Search and filter collected disaster incidents by category, region, date, severity, and keyword.
      </p>

      <form className="card" onSubmit={handleSubmit} style={{ marginBottom: 20 }}>
        <div className="grid grid-3">
          <div>
            <label className="label">Keyword</label>
            <input
              className="input"
              placeholder="e.g. Fiji, earthquake, flood"
              value={filters.q}
              onChange={handleChange("q")}
            />
          </div>

          <div>
            <label className="label">Disaster Category</label>
            <select
              className="input"
              value={filters.disaster_type}
              onChange={handleChange("disaster_type")}
            >
              {CATEGORIES.map((c) => (
                <option key={c} value={c}>
                  {c === "" ? "All categories" : c}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="label">Country / Region</label>
            <input
              className="input"
              placeholder="e.g. India, Fiji, California"
              value={filters.country}
              onChange={handleChange("country")}
            />
          </div>

          <div>
            <label className="label">Start Date</label>
            <input
              className="input"
              type="date"
              value={filters.start_date}
              onChange={handleChange("start_date")}
            />
          </div>

          <div>
            <label className="label">End Date</label>
            <input
              className="input"
              type="date"
              value={filters.end_date}
              onChange={handleChange("end_date")}
            />
          </div>

          <div className="grid grid-2" style={{ gap: 8 }}>
            <div>
              <label className="label">Min Severity</label>
              <input
                className="input"
                type="number"
                min="0"
                max="10"
                step="0.1"
                value={filters.min_severity}
                onChange={handleChange("min_severity")}
              />
            </div>
            <div>
              <label className="label">Max Severity</label>
              <input
                className="input"
                type="number"
                min="0"
                max="10"
                step="0.1"
                value={filters.max_severity}
                onChange={handleChange("max_severity")}
              />
            </div>
          </div>
        </div>

        <div style={{ display: "flex", gap: 10 }}>
          <button className="btn" type="submit" disabled={loading}>
            {loading ? "Searching..." : "Search"}
          </button>
          <button
            className="btn btn-ghost"
            type="button"
            onClick={handleReset}
            disabled={loading}
          >
            Reset
          </button>
        </div>
      </form>

      {error && <div className="error">{error}</div>}

      {loading ? (
        <div>
          <div className="spinner" />
          <div className="loading-text">Loading incidents...</div>
        </div>
      ) : incidents.length === 0 ? (
        <p className="page-subtitle">No incidents match your filters.</p>
      ) : (
        <div className="grid grid-2">
          {incidents.map((inc) => (
            <Link
              key={inc.id}
              to={`/incidents/${inc.id}`}
              className="list-item"
              style={{ display: "block", color: "inherit", marginBottom: 0 }}
            >
              <div style={{ fontWeight: 700, color: "var(--navy)" }}>
                {inc.title}
              </div>
              <div style={{ fontSize: 12, color: "var(--muted)", marginTop: 6 }}>
                {inc.disaster_type} · {inc.country || "Unknown"} ·{" "}
                {inc.event_date ? new Date(inc.event_date).toLocaleDateString() : "Unknown date"}
              </div>
              <div style={{ marginTop: 8 }}>
                <span className={`badge badge-${inc.severity_label || "low"}`}>
                  {inc.severity_label || "unknown"}
                </span>
                {inc.severity_score !== null && (
                  <span style={{ fontSize: 12, color: "var(--muted)", marginLeft: 8 }}>
                    score {inc.severity_score}
                  </span>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}