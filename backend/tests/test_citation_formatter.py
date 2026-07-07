from app.models.document import ChunkMetadata
from app.services.citation_formatter import format_citation


def test_figure_citation_format():
    citation = format_citation(
        ChunkMetadata(
            document_id="d1",
            document_name="paper.pdf",
            page_number=5,
            source_type="figure",
            figure_id="Figure 2",
        )
    )
    assert citation == "[paper.pdf, Figure 2 caption, p. 5]"
