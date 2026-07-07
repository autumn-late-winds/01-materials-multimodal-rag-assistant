import hashlib
from app.models.document import ChunkMetadata, ExtractedFigure, ExtractedTable, ParsedPage, RagChunk


class Chunker:
    def __init__(self, chunk_size: int, chunk_overlap: int):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def from_pages(self, document_id: str, document_name: str, pages: list[ParsedPage]) -> list[RagChunk]:
        chunks: list[RagChunk] = []
        for page in pages:
            for piece in self._split(page.text):
                metadata = ChunkMetadata(
                    document_id=document_id,
                    document_name=document_name,
                    page_number=page.page_number,
                    section_title=page.section_title,
                    source_type="text",
                )
                chunks.append(self._chunk(piece, metadata))
        return chunks

    def from_tables(self, document_id: str, document_name: str, tables: list[ExtractedTable]) -> list[RagChunk]:
        chunks: list[RagChunk] = []
        for table in tables:
            header = table.caption or table.id
            rows = [" | ".join(row) for row in table.rows[:30]]
            text = f"{header}\n" + "\n".join(rows)
            metadata = ChunkMetadata(
                document_id=document_id,
                document_name=document_name,
                page_number=table.page_number,
                source_type="table",
                table_id=table.id,
                caption=table.caption,
            )
            chunks.append(self._chunk(text, metadata))
        return chunks

    def from_figures(self, document_id: str, document_name: str, figures: list[ExtractedFigure]) -> list[RagChunk]:
        chunks: list[RagChunk] = []
        for figure in figures:
            text = "\n".join(part for part in [figure.caption, figure.summary] if part)
            metadata = ChunkMetadata(
                document_id=document_id,
                document_name=document_name,
                page_number=figure.page_number,
                source_type="figure",
                figure_id=figure.id,
                caption=figure.caption,
            )
            chunks.append(self._chunk(text, metadata))
        return chunks

    def _split(self, text: str) -> list[str]:
        normalized = "\n".join(line.strip() for line in text.splitlines() if line.strip())
        if not normalized:
            return []
        pieces: list[str] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.chunk_size, len(normalized))
            pieces.append(normalized[start:end])
            if end == len(normalized):
                break
            start = max(0, end - self.chunk_overlap)
        return pieces

    def _chunk(self, text: str, metadata: ChunkMetadata) -> RagChunk:
        stable = f"{metadata.document_id}:{metadata.page_number}:{metadata.source_type}:{metadata.figure_id}:{metadata.table_id}:{text}"
        chunk_id = hashlib.sha1(stable.encode("utf-8")).hexdigest()
        return RagChunk(id=chunk_id, text=text, metadata=metadata)
