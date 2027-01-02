import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Dashboard from "../Pages/Dashboard";
import api from "../API/client";

vi.mock("../API/client", () => ({
  default: { get: vi.fn() },
}));

const mockSummary = {
  total_incidents: 20,
  by_category: [
    { category: "earthquake", count: 15 },
    { category: "wildfire", count: 5 },
  ],
  by_severity: [{ severity: "low", count: 20 }],
  recent_incidents: [
    {
      id: 1,
      title: "Earthquake in Peru",
      disaster_type: "earthquake",
      country: "Peru",
      severity_label: "low",
      event_date: "2027-01-02T08:59:41Z",
    },
  ],
  trends: [
    { date: "2027-01-01", count: 10 },
    { date: "2027-01-02", count: 10 },
  ],
  freshness: [
    { name: "GDACS", last_fetched_at: "2027-01-02T10:50:30Z" },
    { name: "USGS", last_fetched_at: "2027-01-02T10:50:42Z" },
  ],
};

function renderDashboard() {
  return render(
    <MemoryRouter>
      <Dashboard />
    </MemoryRouter>
  );
}

describe("Dashboard page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("shows loading state first", () => {
    api.get.mockReturnValue(new Promise(() => {}));
    renderDashboard();
    expect(screen.getByText(/loading dashboard/i)).toBeInTheDocument();
  });

  it("renders stat cards and recent incidents after data loads", async () => {
    api.get.mockResolvedValueOnce({ data: mockSummary });
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText("Global Disaster Dashboard")).toBeInTheDocument();
    });

    expect(screen.getByText("Total Incidents")).toBeInTheDocument();
    expect(screen.getByText("20")).toBeInTheDocument();
    expect(screen.getByText("Earthquake in Peru")).toBeInTheDocument();
    expect(screen.getByText("GDACS")).toBeInTheDocument();
  });

  it("shows error message when API fails", async () => {
    api.get.mockRejectedValueOnce(new Error("fail"));
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText(/could not load dashboard analytics/i)).toBeInTheDocument();
    });
  });
});