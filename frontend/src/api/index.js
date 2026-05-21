const API_BASE = import.meta.env.VITE_API_URL || "";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  const contentType = response.headers.get("content-type") || "";
  const payload = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    const message = typeof payload === "string" ? payload : payload.detail || "Ошибка запроса";
    throw new Error(message);
  }

  return payload;
}

export function uploadFile(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/api/upload", {
    method: "POST",
    body: form,
  });
}

export function sendMessage({ sessionId, message, model, history }) {
  return request("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      message,
      model,
      history,
    }),
  });
}

export function getModels() {
  return request("/api/models");
}
