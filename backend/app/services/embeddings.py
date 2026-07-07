import hashlib
import math
import re
from app.config import Settings


class EmbeddingClient:
    def __init__(self, settings: Settings):
        self.settings = settings

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if self.settings.embedding_provider == "sentence_transformers":
            return self._sentence_transformer(texts)
        return [self._hash_embedding(text, self.settings.embedding_dimension) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]

    def _sentence_transformer(self, texts: list[str]) -> list[list[float]]:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            return [self._hash_embedding(text, self.settings.embedding_dimension) for text in texts]
        model = SentenceTransformer(self.settings.embedding_model)
        return [vector.tolist() for vector in model.encode(texts, normalize_embeddings=True)]

    def _hash_embedding(self, text: str, dimension: int) -> list[float]:
        vector = [0.0] * dimension
        tokens = re.findall(r"[A-Za-z0-9_\-\.\u4e00-\u9fff]+", text.lower())
        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "little") % dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vector[index] += sign
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
