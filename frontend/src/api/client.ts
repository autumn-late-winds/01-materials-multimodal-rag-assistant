import type { ChatResponse, DocumentRecord } from "../types/api";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function uploadDocuments(files: FileList): Promise<DocumentRecord[]> {
  const form = new FormData();
  Array.from(files).forEach((file) => form.append("files", file));
  const response = await fetch(`${API_BASE}/documents/upload`, { method: "POST", body: form });
  if (!response.ok) throw new Error(await response.text());
  const data = await response.json();
  return data.documents;
}

export async function listDocuments(): Promise<DocumentRecord[]> {
  const response = await fetch(`${API_BASE}/documents`);
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function indexDocument(documentId: string): Promise<DocumentRecord> {
  const response = await fetch(`${API_BASE}/documents/${documentId}/index`, { method: "POST" });
  if (!response.ok) throw new Error(await response.text());
  const data = await response.json();
  return data.document;
}

export async function askQuestion(question: string, documentIds?: string[]): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, document_ids: documentIds?.length ? documentIds : undefined }),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}
