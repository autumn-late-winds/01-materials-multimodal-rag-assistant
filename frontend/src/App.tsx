import { FormEvent, useEffect, useMemo, useState } from "react";
import { FileSearch, Loader2, MessageSquare, Play, UploadCloud } from "lucide-react";
import { askQuestion, indexDocument, listDocuments, uploadDocuments } from "./api/client";
import type { ChatResponse, DocumentRecord } from "./types/api";

const examples = [
  "What material system is studied in this paper?",
  "What synthesis method was used?",
  "What does Figure 2 show?",
  "What are the reported performance metrics?",
];

export default function App() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [question, setQuestion] = useState(examples[0]);
  const [chat, setChat] = useState<ChatResponse | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listDocuments().then(setDocuments).catch((err) => setError(String(err)));
  }, []);

  const indexedDocuments = useMemo(() => documents.filter((doc) => doc.status === "indexed"), [documents]);
  const selectedSummary = documents.find((doc) => selectedIds.includes(doc.id) && doc.summary)?.summary ?? indexedDocuments[0]?.summary;

  async function refresh() {
    setDocuments(await listDocuments());
  }

  async function onUpload(files: FileList | null) {
    if (!files?.length) return;
    setBusy("Uploading");
    setError(null);
    try {
      const uploaded = await uploadDocuments(files);
      await refresh();
      setSelectedIds((prev) => [...prev, ...uploaded.map((doc) => doc.id)]);
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(null);
    }
  }

  async function onIndex(documentId: string) {
    setBusy(`Indexing ${documentId}`);
    setError(null);
    try {
      await indexDocument(documentId);
      await refresh();
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(null);
    }
  }

  async function onAsk(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    setBusy("Answering");
    setError(null);
    try {
      setChat(await askQuestion(question, selectedIds));
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(null);
    }
  }

  function toggleDocument(id: string) {
    setSelectedIds((current) => (current.includes(id) ? current.filter((item) => item !== id) : [...current, id]));
  }

  return (
    <main className="app-shell">
      <section className="workspace">
        <aside className="left-pane">
          <div className="brand-row">
            <FileSearch size={28} />
            <div>
              <h1>Materials Multimodal RAG</h1>
              <p>PDF ingestion, grounded QA, figure and table evidence.</p>
            </div>
          </div>

          <label className="upload-zone">
            <UploadCloud size={28} />
            <span>Upload materials science PDFs</span>
            <input type="file" accept="application/pdf" multiple onChange={(event) => onUpload(event.target.files)} />
          </label>

          <div className="panel-header">
            <h2>Documents</h2>
            <button className="ghost-button" onClick={refresh}>Refresh</button>
          </div>

          <div className="document-list">
            {documents.length === 0 && <p className="muted">No documents yet.</p>}
            {documents.map((doc) => (
              <article className={`doc-row ${selectedIds.includes(doc.id) ? "selected" : ""}`} key={doc.id}>
                <label className="doc-main">
                  <input type="checkbox" checked={selectedIds.includes(doc.id)} onChange={() => toggleDocument(doc.id)} />
                  <span>
                    <strong>{doc.filename}</strong>
                    <small>{doc.status} · {doc.page_count} pages · {doc.chunk_count} chunks</small>
                  </span>
                </label>
                <button className="icon-button" onClick={() => onIndex(doc.id)} disabled={busy !== null} title="Index document">
                  {busy === `Indexing ${doc.id}` ? <Loader2 className="spin" size={16} /> : <Play size={16} />}
                </button>
                {doc.error && <p className="error-text">{doc.error}</p>}
              </article>
            ))}
          </div>
        </aside>

        <section className="chat-pane">
          <div className="panel-header">
            <div>
              <h2>Grounded Question Answering</h2>
              <p className="muted">{indexedDocuments.length} indexed document(s) available</p>
            </div>
          </div>

          <div className="examples">
            {examples.map((item) => (
              <button key={item} onClick={() => setQuestion(item)}>{item}</button>
            ))}
          </div>

          <form className="question-form" onSubmit={onAsk}>
            <textarea value={question} onChange={(event) => setQuestion(event.target.value)} />
            <button className="primary-button" disabled={busy !== null}>
              {busy === "Answering" ? <Loader2 className="spin" size={18} /> : <MessageSquare size={18} />}
              Ask
            </button>
          </form>

          {error && <div className="error-box">{error}</div>}

          <article className="answer-panel">
            <h3>Answer</h3>
            <pre>{chat?.answer ?? "Upload and index a PDF, then ask a question grounded in the paper evidence."}</pre>
          </article>
        </section>

        <aside className="right-pane">
          <section>
            <h2>Evidence</h2>
            <div className="evidence-list">
              {chat?.evidence.length ? chat.evidence.map((item) => (
                <article className="evidence-card" key={item.chunk_id}>
                  <div className="citation">{item.citation}</div>
                  <p>{item.text}</p>
                  <small>{item.metadata.source_type} · score {item.score.toFixed(3)}</small>
                </article>
              )) : <p className="muted">Retrieved snippets will appear here.</p>}
            </div>
          </section>

          <section>
            <h2>Paper Summary</h2>
            {selectedSummary ? (
              <dl className="summary-grid">
                <dt>Material system</dt><dd>{selectedSummary.material_system}</dd>
                <dt>Objective</dt><dd>{selectedSummary.research_objective}</dd>
                <dt>Preparation</dt><dd>{selectedSummary.preparation_method}</dd>
                <dt>Characterization</dt><dd>{selectedSummary.characterization_methods.join(", ") || "Not enough evidence."}</dd>
                <dt>Metrics</dt><dd>{selectedSummary.key_performance_metrics.join(", ") || "Not enough evidence."}</dd>
              </dl>
            ) : <p className="muted">Index a document to generate a structured summary.</p>}
          </section>
        </aside>
      </section>
    </main>
  );
}
