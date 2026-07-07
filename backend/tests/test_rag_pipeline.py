from app.config import Settings
from app.models.document import ChunkMetadata, RagChunk
from app.services.embeddings import EmbeddingClient
from app.services.rag_pipeline import RagPipeline
from app.services.vector_store import LocalVectorStore


def test_rag_pipeline_returns_citations(tmp_path):
    settings = Settings(data_dir=tmp_path, upload_dir=tmp_path / "uploads", figure_dir=tmp_path / "figures", local_index_path=tmp_path / "index.json")
    chunk = RagChunk(
        id="c1",
        text="The material was synthesized by a hydrothermal method.",
        metadata=ChunkMetadata(document_id="d1", document_name="paper.pdf", page_number=4),
    )
    vector = EmbeddingClient(settings).embed_query(chunk.text)
    LocalVectorStore(settings.local_index_path).upsert([chunk], [vector])
    response = RagPipeline(settings).query("What synthesis method was used?")
    assert response.citations
    assert "[paper.pdf, p. 4]" in response.answer
