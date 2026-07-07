import logging
import re
from pathlib import Path
from app.models.document import ExtractedFigure, ParsedPage
from app.services.vlm_client import VlmClient

logger = logging.getLogger(__name__)


class FigureExtractor:
    def __init__(self, figure_dir: Path, vlm_client: VlmClient):
        self.figure_dir = figure_dir
        self.vlm_client = vlm_client
        self.figure_dir.mkdir(parents=True, exist_ok=True)

    def extract(self, pdf_path: Path, document_id: str, pages: list[ParsedPage]) -> list[ExtractedFigure]:
        figures: list[ExtractedFigure] = []
        captions_by_page = {page.page_number: self._captions(page.text) for page in pages}
        image_paths = self._render_page_images(pdf_path, document_id)

        for page_number, captions in captions_by_page.items():
            for caption in captions:
                figure = ExtractedFigure(
                    id=f"Figure {len(figures) + 1}",
                    page_number=page_number,
                    image_path=image_paths.get(page_number),
                    caption=caption,
                )
                figure.summary = self.vlm_client.summarize_figure(figure.image_path, caption)
                figures.append(figure)

        if not figures:
            for page in pages:
                if any(term in page.text.lower() for term in ["figure", "fig.", "sem", "tem", "xrd", "raman", "xps"]):
                    figure = ExtractedFigure(
                        id=f"Page image {len(figures) + 1}",
                        page_number=page.page_number,
                        image_path=image_paths.get(page.page_number),
                        caption="Page image fallback; explicit figure caption was not detected.",
                    )
                    figure.summary = self.vlm_client.summarize_figure(figure.image_path, figure.caption)
                    figures.append(figure)
        return figures

    def _render_page_images(self, pdf_path: Path, document_id: str) -> dict[int, str]:
        try:
            import fitz
        except ImportError:
            logger.warning("PyMuPDF unavailable; page rendering skipped")
            return {}

        paths: dict[int, str] = {}
        try:
            with fitz.open(pdf_path) as doc:
                for page_index, page in enumerate(doc, start=1):
                    pix = page.get_pixmap(matrix=fitz.Matrix(1.4, 1.4), alpha=False)
                    out = self.figure_dir / f"{document_id}_page_{page_index}.png"
                    pix.save(out)
                    paths[page_index] = str(out)
        except Exception as exc:
            logger.exception("Page rendering failed for %s: %s", pdf_path, exc)
        return paths

    def _captions(self, text: str) -> list[str]:
        pattern = r"((?:Fig\.?|Figure)\s*\d+[A-Za-z]?\s*[\.:].{20,700}?)(?=\n\s*(?:Fig\.?|Figure|Table)\s*\d+|\n\s*\n|$)"
        return [" ".join(match.split()) for match in re.findall(pattern, text, flags=re.IGNORECASE | re.DOTALL)]
