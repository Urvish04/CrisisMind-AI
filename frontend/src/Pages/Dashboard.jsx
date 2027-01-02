import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  LineChart,
  Line,
  CartesianGrid,
} from "recharts";
import api from "../API/client";

const COLORS = ["#0a2540", "#06b6d4", "#38bdf8", "#f59e0b", "#ef4444", "#8b5cf6"];

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/analytics/summary")
      .then((res) => setData(res.data))
      .catch(() => setError("Could not load dashboard analytics"));
  }, []);

  if (error) {
    return (
      <div className="container">
        <div className="error" role="alert">{error}</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="container">
        <div className="spinner" role="status" aria-label="Loading dashboard" />
        <div className="loading-text">Loading dashboard...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <h1 className="page-title">Global Disaster Dashboard</h1>
      <p className="page-subtitle">
        Live overview of collected disaster incidents and AI insights.
      </p>

      <div className="grid grid-4" style={{ marginBottom: 20 }}>
        <div className="card stat-card">
          <div className="stat-label">Total Incidents</div>
          <div className="stat-value">{data.total_incidents}</div>
          <div className="stat-hint">Across all sources</div>
        </div>
        <div className="card stat-card">
          <div className="stat-label">Categories</div>
          <div className="stat-value">{data.by_category.length}</div>
          <div className="stat-hint">Distinct disaster types</div>
        </div>
        <div className="card stat-card">
          <div className="stat-label">Critical / High</div>
          <div className="stat-value">
            {data.by_severity
              .filter((s) => ["high", "critical"].includes(s.severity))
              .reduce((sum, s) => sum + s.count, 0)}
          </div>
          <div className="stat-hint">Reported severity</div>
        </div>
        <div className="card stat-card">
          <div className="stat-label">Data Sources</div>
          <div className="stat-value">{data.freshness.length}</div>
          <div className="stat-hint">Connected feeds</div>
        </div>
      </div>

      <div className="grid grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Incidents by Category</h3>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <BarChart data={data.by_category}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#06b6d4" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Severity Distribution</h3>
          <div style={{ width: "100%", height: 260 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={data.by_severity}
                  dataKey="count"
                  nameKey="severity"
                  outerRadius={90}
                  label
                >
                  {data.by_severity.map((entry, index) => (
                    <Cell key={entry.severity} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <div className="grid grid-2" style={{ marginBottom: 20 }}>
        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Historical Trends</h3>
          <div style={{ width: "100%", height: 240 }}>
            <ResponsiveContainer>
              <LineChart data={data.trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="count"
                  stroke="#0a2540"
                  strokeWidth={2.5}
                  dot={{ r: 3, fill: "#06b6d4" }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Recent Incidents</h3>
          <div>
            {data.recent_incidents.map((inc) => (
              <Link
                to={`/incidents/${inc.id}`}
                key={inc.id}
                className="list-item"
                style={{ display: "block", color: "inherit" }}
              >
                <div style={{ fontWeight: 600, color: "var(--navy)" }}>{inc.title}</div>
                <div style={{ fontSize: 12, color: "var(--muted)", marginTop: 4 }}>
                  {inc.disaster_type} · {inc.country || "Unknown"} ·{" "}
                  <span className={`badge badge-${inc.severity_label || "low"}`}>
                    {inc.severity_label || "unknown"}
                  </span>
                </div>
              </Link>
            ))}
            {data.recent_incidents.length === 0 && (
              <p className="page-subtitle">No incidents yet — run ingestion first.</p>
            )}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0, color: "var(--navy)" }}>Data Freshness</h3>
        <div className="grid grid-2">
          {data.freshness.map((f) => (
            <div key={f.name} className="list-item" style={{ marginBottom: 0 }}>
              <div style={{ fontWeight: 600 }}>{f.name}</div>
              <div style={{ fontSize: 12, color: "var(--muted)" }}>
                Last fetched: {f.last_fetched_at || "never"}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}