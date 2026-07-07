from app.services.vector_store import SearchResult


class Reranker:
    def __init__(self, provider: str = "none"):
        self.provider = provider

    def rerank(self, question: str, results: list[SearchResult]) -> list[SearchResult]:
        if self.provider == "none":
            return results
        question_terms = {term.lower() for term in question.split() if len(term) > 2}
        for result in results:
            text_terms = set(result.chunk.text.lower().split())
            lexical_boost = len(question_terms & text_terms) / max(len(question_terms), 1)
            result.score = result.score + 0.1 * lexical_boost
        return sorted(results, key=lambda item: item.score, reverse=True)
