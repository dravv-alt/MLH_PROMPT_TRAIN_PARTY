const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

function authHeaders(token) {
  return token
    ? {
        Authorization: `Bearer ${token}`,
      }
    : {};
}

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let detail = { message: "Something went wrong." };
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch {
      // Ignore non-JSON error bodies.
    }
    const error = new Error(detail.message || "Request failed.");
    error.code = detail.code || "request_failed";
    error.status = response.status;
    throw error;
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export function sendChatMessage(message, sessionId, casualMode, token) {
  return request("/chat", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({ message, session_id: sessionId, casual_mode: casualMode }),
  });
}

export function getSessionTurns(sessionId, token) {
  return request(`/sessions/${encodeURIComponent(sessionId)}/turns`, {
    headers: authHeaders(token),
  });
}

export function suggestJournalEntries(sessionId, maxSuggestions, token) {
  return request("/journal/suggest", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify({
      session_id: sessionId,
      max_suggestions: maxSuggestions,
    }),
  });
}

export function createJournalEntry(payload, token) {
  return request("/journal/create", {
    method: "POST",
    headers: authHeaders(token),
    body: JSON.stringify(payload),
  });
}

export function listJournalEntries(token) {
  return request("/journal", {
    headers: authHeaders(token),
  });
}

export function updateJournalEntry(entryId, payload, token) {
  return request(`/journal/${entryId}`, {
    method: "PATCH",
    headers: authHeaders(token),
    body: JSON.stringify(payload),
  });
}

export function deleteJournalEntry(entryId, token) {
  return request(`/journal/${entryId}`, {
    method: "DELETE",
    headers: authHeaders(token),
  });
}

export function getEmergencyResources() {
  return request("/resources/emergency");
}
