import json
import math
from pathlib import Path
from app.models.document import RagChunk


class SearchResult:
    def __init__(self, chunk: RagChunk, score: float):
        self.chunk = chunk
        self.score = score


class LocalVectorStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def upsert(self, chunks: list[RagChunk], vectors: list[list[float]]) -> None:
        records = self._load()
        incoming_ids = {chunk.id for chunk in chunks}
        records = [record for record in records if record["chunk"]["id"] not in incoming_ids]
        for chunk, vector in zip(chunks, vectors):
            records.append({"chunk": chunk.model_dump(mode="json"), "vector": vector})
        self._save(records)

    def delete_document(self, document_id: str) -> None:
        records = [record for record in self._load() if record["chunk"]["metadata"]["document_id"] != document_id]
        self._save(records)

    def search(
        self,
        query_vector: list[float],
        top_k: int,
        document_ids: list[str] | None = None,
    ) -> list[SearchResult]:
        results: list[SearchResult] = []
        allowed = set(document_ids or [])
        for record in self._load():
            chunk = RagChunk.model_validate(record["chunk"])
            if allowed and chunk.metadata.document_id not in allowed:
                continue
            score = self._cosine(query_vector, record["vector"])
            results.append(SearchResult(chunk=chunk, score=score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]

    def _load(self) -> list[dict]:
        if not self.path.exists():
            return []
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self, records: list[dict]) -> None:
        self.path.write_text(json.dumps(records, indent=2), encoding="utf-8")

    def _cosine(self, left: list[float], right: list[float]) -> float:
        if not left or not right:
            return 0.0
        size = min(len(left), len(right))
        dot = sum(left[i] * right[i] for i in range(size))
        left_norm = math.sqrt(sum(value * value for value in left[:size])) or 1.0
        right_norm = math.sqrt(sum(value * value for value in right[:size])) or 1.0
        return dot / (left_norm * right_norm)
