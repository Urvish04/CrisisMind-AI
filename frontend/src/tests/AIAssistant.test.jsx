import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import AIAssistant from "../Pages/AIAssistant";
import api from "../API/client";

vi.mock("../API/client", () => ({
  default: { post: vi.fn() },
}));

describe("AIAssistant page", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders initial greeting and suggestion chips", () => {
    render(<AIAssistant />);
    expect(screen.getByText(/hello — i am crisismind ai/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /what are the latest reported earthquakes/i })
    ).toBeInTheDocument();
  });

  it("sends question and displays answer with citations", async () => {
    api.post.mockResolvedValueOnce({
      data: {
        answer: "Latest earthquake in Peru [1].",
        citations: [
          {
            incident_id: 1,
            title: "Earthquake in Peru",
            source_url: "https://example.com/peru",
            score: 0.9,
          },
        ],
      },
    });

    render(<AIAssistant />);

    fireEvent.click(
      screen.getByRole("button", { name: /what are the latest reported earthquakes/i })
    );

    await waitFor(() => {
      expect(screen.getByText(/latest earthquake in peru/i)).toBeInTheDocument();
    });
    expect(screen.getByText(/\[1\] Earthquake in Peru/i)).toBeInTheDocument();
  });

  it("shows fallback message when API fails", async () => {
    api.post.mockRejectedValueOnce(new Error("fail"));
    render(<AIAssistant />);

    const input = screen.getByPlaceholderText(/ask about recent disasters/i);
    fireEvent.change(input, { target: { value: "test question" } });
    fireEvent.click(screen.getByRole("button", { name: /send/i }));

    await waitFor(() => {
      expect(screen.getByText(/temporarily unavailable/i)).toBeInTheDocument();
    });
  });
});