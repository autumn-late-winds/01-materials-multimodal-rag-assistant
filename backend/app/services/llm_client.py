from app.services.citation_formatter import format_citation
from app.services.vector_store import SearchResult


class LlmClient:
    def __init__(self, provider: str = "template"):
        self.provider = provider

    def answer(self, question: str, evidence: list[SearchResult]) -> str:
        if not evidence:
            return (
                "1. Direct answer.\n"
                "The uploaded documents do not provide enough evidence to answer this question.\n\n"
                "2. Evidence based details.\nNo relevant retrieved context was found.\n\n"
                "3. Citations.\nNone.\n\n"
                "4. Limitations or missing evidence.\nPlease upload and index relevant papers or supplements."
            )

        cited = [format_citation(item.chunk.metadata) for item in evidence[:4]]
        details = "\n".join(
            f"- {item.chunk.text[:520].strip()} {format_citation(item.chunk.metadata)}"
            for item in evidence[:4]
        )
        return (
            "1. Direct answer.\n"
            "Based on the retrieved document evidence, the most relevant information is summarized below. "
            "For high precision scientific interpretation, review the cited snippets and original pages.\n\n"
            "2. Evidence based details.\n"
            f"{details}\n\n"
            "3. Citations.\n"
            + "\n".join(f"- {citation}" for citation in dict.fromkeys(cited))
            + "\n\n4. Limitations or missing evidence.\n"
            "This MVP answer is grounded only in retrieved chunks. If a detail is not present in the evidence above, "
            "the uploaded documents do not provide enough evidence for that detail."
        )
