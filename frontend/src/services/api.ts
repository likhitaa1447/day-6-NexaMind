const API_BASE = "/api";

export async function postChat(
  message: string,
  mode: "general" | "document" | "hybrid",
  conversationId?: string,
) {
  const response = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      mode,
      conversation_id: conversationId,
      workspace_id: "default",
    }),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "The assistant could not complete this request.");
  }
  return response.json();
}

export async function uploadDocument(file: File) {
  const form = new FormData();
  form.append("file", file);
  const response = await fetch(`${API_BASE}/documents/upload?workspace_id=default`, {
    method: "POST",
    body: form,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "Upload failed.");
  }
  return response.json();
}

export async function listDocuments() {
  const response = await fetch(`${API_BASE}/documents?workspace_id=default`);
  if (!response.ok) throw new Error("Could not load documents.");
  return response.json();
}
