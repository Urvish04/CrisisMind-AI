import { useEffect, useMemo, useState } from "react";
import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import api from "../API/client";

const defaultIcon = new L.Icon({
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

const colorIcon = (color) =>
  new L.Icon({
    iconUrl: `https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-2x-${color}.png`,
    shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
    iconSize: [25, 41],
    iconAnchor: [12, 41],
    popupAnchor: [1, -34],
    shadowSize: [41, 41],
  });

const ICONS = {
  earthquake: colorIcon("orange"),
  flood: colorIcon("blue"),
  storm: colorIcon("violet"),
  wildfire: colorIcon("red"),
  other: defaultIcon,
};

const CATEGORIES = ["all", "earthquake", "flood", "storm", "wildfire", "other"];

export default function MapView() {
  const [incidents, setIncidents] = useState([]);
  const [category, setCategory] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .get("/incidents?limit=100")
      .then((res) => setIncidents(res.data))
      .catch(() => setError("Could not load incidents for the map"))
      .finally(() => setLoading(false));
  }, []);

  const filtered = useMemo(() => {
    if (category === "all") return incidents;
    return incidents.filter((i) => (i.disaster_type || "other") === category);
  }, [incidents, category]);

  if (loading) {
    return (
      <div className="container">
        <div className="spinner" role="status" aria-label="Loading map" />
        <div className="loading-text">Loading map...</div>
      </div>
    );
  }

  return (
    <div className="container">
      <h1 className="page-title">Global Disaster Map</h1>
      <p className="page-subtitle">
        Interactive OpenStreetMap view of collected disaster incidents.
      </p>

      {error && <div className="error" role="alert">{error}</div>}

      <div className="suggestion-chips" style={{ marginBottom: 14 }}>
        {CATEGORIES.map((cat) => (
          <button
            key={cat}
            className="chip"
            onClick={() => setCategory(cat)}
            style={{
              background: category === cat ? "#0a2540" : "#fff",
              color: category === cat ? "#fff" : "#0a2540",
              borderColor: category === cat ? "#0a2540" : "var(--border)",
              textTransform: "capitalize",
            }}
          >
            {cat}
          </button>
        ))}
        <span className="chip" style={{ pointerEvents: "none" }}>
          Showing {filtered.length} of {incidents.length}
        </span>
      </div>

      <div className="card" style={{ padding: 0, overflow: "hidden" }}>
        <div
          style={{ height: 540, width: "100%" }}
          aria-label="Interactive global disaster map"
        >
          <MapContainer
            center={[20, 0]}
            zoom={2}
            style={{ height: "100%", width: "100%" }}
            scrollWheelZoom={true}
          >
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            {filtered.map((inc) => (
              <Marker
                key={inc.id}
                position={[inc.latitude, inc.longitude]}
                icon={ICONS[inc.disaster_type] || defaultIcon}
              >
                <Popup>
                  <strong>{inc.title}</strong>
                  <br />
                  {inc.disaster_type} · {inc.country || "Unknown"}
                  <br />
                  Severity: {inc.severity_label || "unknown"}
                  <br />
                  <a
                    href={`/incidents/${inc.id}`}
                    style={{ color: "#06b6d4", fontWeight: 600 }}
                  >
                    View details →
                  </a>
                </Popup>
              </Marker>
            ))}
          </MapContainer>
        </div>
      </div>
    </div>
  );
}