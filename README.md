# Materials Multimodal RAG Assistant

An MVP web application for materials science papers. It uploads PDFs, extracts page text, tables, figure/page evidence, builds a citation-preserving RAG index, and answers questions with retrieved evidence.

## Web Preview

![Materials Multimodal RAG Assistant dashboard](docs/images/dashboard.png)

## Visual Demo Flow

![Upload, index, retrieve, and cite](docs/images/workflow.svg)

## What Works Now

- Upload one or more PDF files.
- Store uploaded files under `backend/data/uploads`.
- Parse page text with PyMuPDF.
- Extract tables with `pdfplumber` when possible.
- Render page images and detect figure captions with heuristics.
- Generate placeholder figure summaries when no VLM provider is configured.
- Chunk text, tables, and figure captions with document/page/source metadata.
- Build a local JSON vector index using deterministic hash embeddings by default.
- Retrieve evidence and answer with citation markers such as `[PaperName.pdf, p. 3]`.
- Generate a lightweight structured paper summary from indexed chunks.
- React workbench UI with upload, document status, chat, evidence, and summary panels.

## Architecture

```text
React/Vite UI
  | upload/query
FastAPI backend
  |-- documents router
  |-- chat router
  |
  |-- ingestion service
      |-- PyMuPDF page text + rendering
      |-- pdfplumber table extraction
      |-- caption/page-image figure fallback
      |-- chunker with citation metadata
      |-- embedding client
      |-- local vector store
  |
  |-- RAG pipeline
      |-- embed query
      |-- retrieve top-k chunks
      |-- optional reranker hook
      |-- grounded answer formatter
```

## Local Setup

### Option A: Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: `http://localhost:5173`
- Backend docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

### Option B: Run Backend and Frontend Separately

Backend:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Optional semantic embeddings:

```bash
pip install -r requirements-optional.txt
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

- `GET /health`
- `POST /documents/upload`
- `GET /documents`
- `POST /documents/{document_id}/index`
- `GET /documents/{document_id}/summary`
- `POST /chat/query`

## Example Questions

- What material system is studied in this paper?
- What synthesis method was used?
- What are the key processing conditions?
- What characterization methods were used?
- What does Figure 2 show?
- What does the SEM image suggest about morphology?
- What are the reported performance metrics?
- Compare the synthesis methods across uploaded papers.

## Configuration

The default MVP works without API keys:

- `EMBEDDING_PROVIDER=hash`
- `VECTOR_STORE_PROVIDER=local`
- `CHAT_PROVIDER=template`
- `VLM_PROVIDER=placeholder`

Later replacements are intentionally isolated:

- `app/services/embeddings.py`
- `app/services/reranker.py`
- `app/services/llm_client.py`
- `app/services/vlm_client.py`
- `app/services/vector_store.py`

## Testing

```bash
cd backend
python -B -m pytest -p no:cacheprovider
```

Frontend build:

```bash
cd frontend
npm run build
```

Optional browser UI smoke test:

```bash
cd frontend
npx playwright install chromium
$env:E2E_PDF_PATH="C:\path\to\paper.pdf"
npm run e2e:ui
```

## Limitations and TODO

- Qdrant is included in Compose, but this phase uses the local vector store by default.
- The answer generator is a grounded template, not a real LLM call yet.
- VLM summaries are placeholders unless a provider implementation is added.
- Figure extraction uses caption heuristics and page rendering, not precise figure bounding boxes.
- Table extraction depends on PDF quality.
- Future phases should add OpenAI-compatible chat/VLM clients, Qdrant upsert/search, stronger reranking, async indexing jobs, and richer tests with synthetic PDFs.
