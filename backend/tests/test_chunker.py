from app.services.chunker import Chunker
from app.models.document import ParsedPage


def test_chunker_preserves_citation_metadata():
    chunker = Chunker(chunk_size=40, chunk_overlap=5)
    chunks = chunker.from_pages(
        "doc-1",
        "paper.pdf",
        [ParsedPage(page_number=3, text="Materials synthesis used annealing at 500 C.", section_title="Methods")],
    )
    assert chunks
    assert chunks[0].metadata.document_name == "paper.pdf"
    assert chunks[0].metadata.page_number == 3
    assert chunks[0].metadata.section_title == "Methods"
