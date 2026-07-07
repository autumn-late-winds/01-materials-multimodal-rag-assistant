from datetime import UTC, datetime
from enum import Enum
from pydantic import BaseModel, Field


class DocumentStatus(str, Enum):
    uploaded = "uploaded"
    indexing = "indexing"
    indexed = "indexed"
    failed = "failed"


def utc_now() -> datetime:
    return datetime.now(UTC)


class ChunkMetadata(BaseModel):
    document_id: str
    document_name: str
    page_number: int | None = None
    section_title: str | None = None
    source_type: str = "text"
    figure_id: str | None = None
    table_id: str | None = None
    caption: str | None = None


class RagChunk(BaseModel):
    id: str
    text: str
    metadata: ChunkMetadata


class ParsedPage(BaseModel):
    page_number: int
    text: str
    section_title: str | None = None


class ExtractedTable(BaseModel):
    id: str
    page_number: int
    rows: list[list[str]]
    caption: str | None = None


class ExtractedFigure(BaseModel):
    id: str
    page_number: int
    image_path: str | None = None
    caption: str | None = None
    summary: str | None = None


class PaperSummary(BaseModel):
    material_system: str = "Not enough evidence in indexed documents."
    research_objective: str = "Not enough evidence in indexed documents."
    preparation_method: str = "Not enough evidence in indexed documents."
    characterization_methods: list[str] = Field(default_factory=list)
    key_performance_metrics: list[str] = Field(default_factory=list)
    main_conclusions: list[str] = Field(default_factory=list)
    limitations_or_open_questions: list[str] = Field(default_factory=list)
    citations: list[str] = Field(default_factory=list)


class DocumentRecord(BaseModel):
    id: str
    filename: str
    path: str
    status: DocumentStatus = DocumentStatus.uploaded
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)
    page_count: int = 0
    chunk_count: int = 0
    figure_count: int = 0
    table_count: int = 0
    error: str | None = None
    summary: PaperSummary | None = None
