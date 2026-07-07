from pydantic import BaseModel
from app.models.document import ChunkMetadata, DocumentRecord, PaperSummary


class UploadResponse(BaseModel):
    documents: list[DocumentRecord]


class IndexResponse(BaseModel):
    document: DocumentRecord
    message: str


class EvidenceItem(BaseModel):
    chunk_id: str
    text: str
    score: float
    metadata: ChunkMetadata
    citation: str


class ChatRequest(BaseModel):
    question: str
    document_ids: list[str] | None = None
    top_k: int | None = None


class ChatResponse(BaseModel):
    answer: str
    citations: list[str]
    evidence: list[EvidenceItem]


class SummaryResponse(BaseModel):
    document_id: str
    summary: PaperSummary
