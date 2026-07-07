import logging
import re
from pathlib import Path
from app.models.document import ParsedPage

logger = logging.getLogger(__name__)


SECTION_PATTERNS = [
    r"^\s*(abstract|introduction|experimental|methods?|results|discussion|conclusions?)\s*$",
    r"^\s*\d+\.?\s+[A-Z][A-Za-z\s\-]{3,80}$",
]


class PdfParser:
    def parse_pages(self, pdf_path: Path) -> list[ParsedPage]:
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError("PyMuPDF is required for PDF parsing. Install backend requirements.") from exc

        pages: list[ParsedPage] = []
        current_section: str | None = None
        with fitz.open(pdf_path) as doc:
            for page_index, page in enumerate(doc, start=1):
                text = page.get_text("text") or ""
                section = self._detect_section(text) or current_section
                if section:
                    current_section = section
                pages.append(ParsedPage(page_number=page_index, text=text, section_title=section))
        return pages

    def _detect_section(self, text: str) -> str | None:
        for line in text.splitlines()[:18]:
            normalized = line.strip()
            if not normalized or len(normalized) > 90:
                continue
            for pattern in SECTION_PATTERNS:
                if re.match(pattern, normalized, flags=re.IGNORECASE):
                    return normalized
        return None
