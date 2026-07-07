import shutil
import uuid
from pathlib import Path
from fastapi import UploadFile
from app.config import Settings
from app.models.document import DocumentRecord, DocumentStatus
from app.services.chunker import Chunker
from app.services.document_store import DocumentStore
from app.services.embeddings import EmbeddingClient
from app.services.figure_extractor import FigureExtractor
from app.services.pdf_parser import PdfParser
from app.services.summarizer import PaperSummarizer
from app.services.table_extractor import TableExtractor
from app.services.vector_store import LocalVectorStore
from app.services.vlm_client import VlmClient


class IngestionService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.store = DocumentStore(settings.metadata_path)
        self.parser = PdfParser()
        self.table_extractor = TableExtractor()
        self.figure_extractor = FigureExtractor(settings.figure_dir, VlmClient(settings.vlm_provider))
        self.chunker = Chunker(settings.chunk_size, settings.chunk_overlap)
        self.embeddings = EmbeddingClient(settings)
        self.vector_store = LocalVectorStore(settings.local_index_path)
        self.summarizer = PaperSummarizer()

    async def save_uploads(self, files: list[UploadFile]) -> list[DocumentRecord]:
        records: list[DocumentRecord] = []
        for file in files:
            document_id = str(uuid.uuid4())
            safe_name = Path(file.filename or f"{document_id}.pdf").name
            out_path = self.settings.upload_dir / f"{document_id}_{safe_name}"
            with out_path.open("wb") as target:
                shutil.copyfileobj(file.file, target)
            record = DocumentRecord(id=document_id, filename=safe_name, path=str(out_path))
            self.store.upsert(record)
            records.append(record)
        return records

    def index_document(self, document_id: str) -> DocumentRecord:
        record = self.store.get(document_id)
        if record is None:
            raise FileNotFoundError(f"Document {document_id} was not found")

        record.status = DocumentStatus.indexing
        record.error = None
        self.store.upsert(record)

        try:
            pdf_path = Path(record.path)
            pages = self.parser.parse_pages(pdf_path)
            tables = self.table_extractor.extract(pdf_path)
            figures = self.figure_extractor.extract(pdf_path, record.id, pages)
            chunks = (
                self.chunker.from_pages(record.id, record.filename, pages)
                + self.chunker.from_tables(record.id, record.filename, tables)
                + self.chunker.from_figures(record.id, record.filename, figures)
            )
            vectors = self.embeddings.embed_texts([chunk.text for chunk in chunks])
            self.vector_store.delete_document(record.id)
            if chunks:
                self.vector_store.upsert(chunks, vectors)

            record.status = DocumentStatus.indexed
            record.page_count = len(pages)
            record.table_count = len(tables)
            record.figure_count = len(figures)
            record.chunk_count = len(chunks)
            record.summary = self.summarizer.summarize(chunks)
        except Exception as exc:
            record.status = DocumentStatus.failed
            record.error = str(exc)
        return self.store.upsert(record)
