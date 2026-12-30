import { useAuth } from "@clerk/react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { sendChatMessage } from "../services/api";

export default function ChatPage() {
  const { getToken } = useAuth();
  const [messages, setMessages] = useState([]);
  const [draft, setDraft] = useState("");
  const [sessionId, setSessionId] = useState(null);
  const [casualMode, setCasualMode] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!draft.trim() || loading) {
      return;
    }

    const userText = draft.trim();
    setError("");
    setDraft("");
    setLoading(true);
    setMessages((prev) => [...prev, { role: "user", text: userText }]);

    try {
      const clerkToken = await getToken();
      if (!clerkToken) {
        throw new Error("Authentication token not available. Please sign in again.");
      }

      const response = await sendChatMessage(userText, sessionId, casualMode, clerkToken);
      setSessionId(response.session_id);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: response.response_text,
        },
      ]);
    } catch (apiError) {
      setError(apiError.message || "Unable to generate a response.");
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text:
            "I hear you, and what you are sharing matters. I am having a moment of difficulty connecting right now, but I am still here with you.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="page-panel chat-panel">
      <div className="chat-header">
        <h1>Reflective conversation</h1>
        <label className="toggle-row" htmlFor="casual-mode">
          <input
            id="casual-mode"
            type="checkbox"
            checked={casualMode}
            onChange={(event) => setCasualMode(event.target.checked)}
          />
          Casual Mode
        </label>
      </div>
      {sessionId ? (
        <p className="muted">
          Active session: {sessionId} |{" "}
          <Link to={`/journal?session_id=${encodeURIComponent(sessionId)}`}>Save a journal snapshot</Link>
        </p>
      ) : null}

      <div className="timeline" aria-live="polite">
        {messages.length === 0 ? (
          <p className="muted">Start by sharing what is on your mind. Sanctuary will reflect without advice or diagnosis.</p>
        ) : null}
        {messages.map((message, index) => (
          <article key={`${message.role}-${index}`} className={`bubble ${message.role}`}>
            <p>{message.text}</p>
          </article>
        ))}
        {loading ? <p className="muted">Building reflection...</p> : null}
      </div>

      <form onSubmit={handleSubmit} className="chat-form">
        <textarea
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          rows={4}
          maxLength={2000}
          placeholder="Write what happened and what feels heavy right now..."
          disabled={loading}
          required
        />
        {error ? <p className="error-text">{error}</p> : null}
        <button className="primary-btn" type="submit" disabled={loading || !draft.trim()}>
          {loading ? "Reflecting..." : "Send"}
        </button>
      </form>
    </section>
  );
}
