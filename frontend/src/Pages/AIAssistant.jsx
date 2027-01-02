import { useState } from "react";
import api from "../API/client";

const SUGGESTIONS = [
  "What are the latest reported earthquakes?",
  "Which incidents have high estimated severity?",
  "Summarize the available information about the Fiji earthquake.",
  "What information is available about recent wildfires?",
];

export default function AIAssistant() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async (question) => {
    const q = (question || input).trim();
    if (!q || loading) return;

    const userMsg = { role: "user", text: q };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await api.post("/ai/chat", { question: q, limit: 5 });
      setMessages((prev) => [
        ...prev,
        {
          role: "ai",
          text: res.data.answer || "No answer returned.",
          citations: res.data.citations || [],
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          role: "ai",
          text: "The AI assistant is temporarily unavailable. Please try again shortly.",
          citations: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage();
  };

  return (
    <div className="container">
      <h1 className="page-title">AI Assistant</h1>
      <p className="page-subtitle">
        Ask questions about collected disaster incidents. Answers cite retrieved sources.
      </p>

      <div className="card">
        <div className="chat-box">
          <div className="chat-messages" aria-live="polite" aria-label="Chat messages">
            {messages.length === 0 && (
              <div className="msg msg-ai">
                Hello — I am CrisisMind AI. Ask me about recent earthquakes, floods,
                wildfires, storms, severity assessments, or specific incidents.
              </div>
            )}

            {messages.map((m, idx) => (
              <div
                key={idx}
                className={`msg ${m.role === "user" ? "msg-user" : "msg-ai"}`}
              >
                {m.text}
                {m.role === "ai" && m.citations?.length > 0 && (
                  <div className="citations">
                    <strong>Sources:</strong>
                    {m.citations.map((c, i) => (
                      <a
                        key={i}
                        href={c.source_url || "#"}
                        target="_blank"
                        rel="noreferrer"
                      >
                        [{i + 1}] {c.title} (score {c.score})
                      </a>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="msg msg-ai" aria-live="polite">
                Thinking...
              </div>
            )}
          </div>

          <div className="suggestion-chips">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                className="chip"
                onClick={() => sendMessage(s)}
                disabled={loading}
              >
                {s}
              </button>
            ))}
          </div>

          <form onSubmit={handleSubmit} style={{ display: "flex", gap: 8 }}>
            <input
              className="input"
              style={{ marginBottom: 0, flex: 1 }}
              placeholder="Ask about recent disasters..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
              aria-label="Ask the AI assistant a question"
            />
            <button className="btn" disabled={loading || !input.trim()}>
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}