from app.models.document import ChunkMetadata, RagChunk
from app.services.vector_store import LocalVectorStore


def test_local_vector_store_retrieves_by_similarity(tmp_path):
    store = LocalVectorStore(tmp_path / "index.json")
    chunk = RagChunk(
        id="c1",
        text="XRD confirms phase purity.",
        metadata=ChunkMetadata(document_id="d1", document_name="paper.pdf", page_number=2),
    )
    store.upsert([chunk], [[1.0, 0.0]])
    results = store.search([1.0, 0.0], top_k=1)
    assert results[0].chunk.id == "c1"
    assert results[0].score > 0.99
