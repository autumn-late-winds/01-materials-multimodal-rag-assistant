import logging
import re
from pathlib import Path
from app.models.document import ExtractedTable

logger = logging.getLogger(__name__)


class TableExtractor:
    def extract(self, pdf_path: Path) -> list[ExtractedTable]:
        try:
            import pdfplumber
        except ImportError:
            logger.warning("pdfplumber unavailable; table extraction skipped")
            return []

        tables: list[ExtractedTable] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_index, page in enumerate(pdf.pages, start=1):
                    page_tables = page.extract_tables() or []
                    page_text = page.extract_text() or ""
                    caption = self._caption_for_page(page_text, "Table")
                    for table_index, rows in enumerate(page_tables, start=1):
                        cleaned = [["" if cell is None else str(cell) for cell in row] for row in rows if row]
                        if cleaned:
                            tables.append(
                                ExtractedTable(
                                    id=f"Table {len(tables) + 1}",
                                    page_number=page_index,
                                    rows=cleaned,
                                    caption=caption,
                                )
                            )
        except Exception as exc:
            logger.exception("Table extraction failed for %s: %s", pdf_path, exc)
        return tables

    def _caption_for_page(self, text: str, label: str) -> str | None:
        pattern = rf"({label}\s+\d+[\s\S]{{0,350}}?)(?:\n\s*\n|\n[A-Z][a-z]+|\Z)"
        match = re.search(pattern, text, flags=re.IGNORECASE)
        return " ".join(match.group(1).split()) if match else None
