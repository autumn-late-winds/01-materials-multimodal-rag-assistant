from app.config import Settings
from app.schemas.api import ChatResponse, EvidenceItem
from app.services.citation_formatter import format_citation
from app.services.embeddings import EmbeddingClient
from app.services.llm_client import LlmClient
from app.services.reranker import Reranker
from app.services.vector_store import LocalVectorStore


class RagPipeline:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.embeddings = EmbeddingClient(settings)
        self.vector_store = LocalVectorStore(settings.local_index_path)
        self.reranker = Reranker(settings.reranker_provider)
        self.llm = LlmClient(settings.chat_provider)

    def query(self, question: str, document_ids: list[str] | None = None, top_k: int | None = None) -> ChatResponse:
        query_vector = self.embeddings.embed_query(question)
        results = self.vector_store.search(query_vector, top_k or self.settings.retrieval_top_k, document_ids)
        results = self.reranker.rerank(question, results)
        evidence = [
            EvidenceItem(
                chunk_id=result.chunk.id,
                text=result.chunk.text,
                score=result.score,
                metadata=result.chunk.metadata,
                citation=format_citation(result.chunk.metadata),
            )
            for result in results
        ]
        answer = self.llm.answer(question, results)
        citations = list(dict.fromkeys(item.citation for item in evidence))
        return ChatResponse(answer=answer, citations=citations, evidence=evidence)
