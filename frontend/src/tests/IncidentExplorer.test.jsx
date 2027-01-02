import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import IncidentExplorer from "../Pages/IncidentExplorer";
import api from "../API/client";

vi.mock("../API/client", () => ({
  default: { get: vi.fn() },
}));

const mockIncidents = [
  {
    id: 1,
    title: "Earthquake in Peru",
    disaster_type: "earthquake",
    country: "Peru",
    event_date: "2027-01-02T08:59:41Z",
    severity_label: "low",
    severity_score: 3.0,
  },
  {
    id: 2,
    title: "Forest fires in Ghana",
    disaster_type: "wildfire",
    country: "Ghana",
    event_date: "2026-12-24T00:00:00Z",
    severity_label: "low",
    severity_score: 3.0,
  },
];

function renderExplorer() {
  return render(
    <MemoryRouter>
      <IncidentExplorer />
    </MemoryRouter>
  );
}

describe("IncidentExplorer page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders search form and initial incidents", async () => {
    api.get.mockResolvedValueOnce({ data: mockIncidents });
    renderExplorer();

    expect(screen.getByText("Incident Explorer")).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/e.g. Fiji, earthquake, flood/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /search/i })).toBeInTheDocument();

    await waitFor(() => {
      expect(screen.getByText("Earthquake in Peru")).toBeInTheDocument();
      expect(screen.getByText("Forest fires in Ghana")).toBeInTheDocument();
    });
  });

  it("applies keyword filter when searching", async () => {
    api.get.mockResolvedValueOnce({ data: mockIncidents });
    renderExplorer();

    await waitFor(() => {
      expect(screen.getByText("Earthquake in Peru")).toBeInTheDocument();
    });

    api.get.mockResolvedValueOnce({ data: [mockIncidents[0]] });

    fireEvent.change(screen.getByPlaceholderText(/e.g. Fiji, earthquake, flood/i), {
      target: { value: "Peru" },
    });
    fireEvent.click(screen.getByRole("button", { name: /search/i }));

    await waitFor(() => {
      expect(api.get).toHaveBeenCalledWith(
        "/incidents",
        expect.objectContaining({
          params: expect.objectContaining({ q: "Peru" }),
        })
      );
    });
  });

  it("shows empty message when no incidents match", async () => {
    api.get.mockResolvedValueOnce({ data: [] });
    renderExplorer();

    await waitFor(() => {
      expect(screen.getByText(/no incidents match your filters/i)).toBeInTheDocument();
    });
  });

  it("shows error when API fails", async () => {
    api.get.mockRejectedValueOnce(new Error("fail"));
    renderExplorer();

    await waitFor(() => {
      expect(screen.getByText(/could not load incidents/i)).toBeInTheDocument();
    });
  });
});