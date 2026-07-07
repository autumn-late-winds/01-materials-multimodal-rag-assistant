import re
from app.models.document import PaperSummary, RagChunk
from app.services.citation_formatter import format_citation


class PaperSummarizer:
    def summarize(self, chunks: list[RagChunk]) -> PaperSummary:
        text_chunks = [chunk for chunk in chunks if chunk.metadata.source_type == "text"]
        joined = "\n".join(chunk.text for chunk in text_chunks[:12])
        citations = list(dict.fromkeys(format_citation(chunk.metadata) for chunk in text_chunks[:5]))
        methods = self._find_methods(joined)
        metrics = self._find_metrics(joined)
        characterization = self._find_characterization(joined)
        return PaperSummary(
            material_system=self._sentence_with(joined, ["material", "composite", "alloy", "polymer", "cathode", "anode"]),
            research_objective=self._sentence_with(joined, ["aim", "objective", "purpose", "develop", "investigate"]),
            preparation_method=self._sentence_with(joined, ["synth", "fabricat", "prepared", "anneal", "hydrothermal", "sol-gel"]),
            characterization_methods=characterization,
            key_performance_metrics=metrics,
            main_conclusions=[self._sentence_with(joined, ["conclusion", "demonstrat", "show", "improve"])],
            limitations_or_open_questions=[] if joined else ["No indexed text evidence was available."],
            citations=citations,
        )

    def _sentence_with(self, text: str, needles: list[str]) -> str:
        sentences = re.split(r"(?<=[.!?])\s+", text)
        for sentence in sentences:
            lower = sentence.lower()
            if any(needle in lower for needle in needles):
                return sentence[:600].strip()
        return "Not enough evidence in indexed documents."

    def _find_characterization(self, text: str) -> list[str]:
        methods = ["SEM", "TEM", "XRD", "Raman", "FTIR", "XPS", "UV-vis", "stress-strain", "electrochemical"]
        lower = text.lower()
        return [method for method in methods if method.lower() in lower]

    def _find_methods(self, text: str) -> list[str]:
        keywords = ["hydrothermal", "sol-gel", "annealing", "electrospinning", "sputtering", "CVD"]
        lower = text.lower()
        return [keyword for keyword in keywords if keyword.lower() in lower]

    def _find_metrics(self, text: str) -> list[str]:
        patterns = [
            r"\d+\.?\d*\s*(?:mAh\s*g-?1|mA\s*h\s*g-?1|%|MPa|GPa|S\s*cm-?1|W\s*h\s*kg-?1)",
            r"\d+\.?\d*\s*(?:cm2\s*g-?1|m2\s*g-?1)",
        ]
        found: list[str] = []
        for pattern in patterns:
            found.extend(re.findall(pattern, text, flags=re.IGNORECASE))
        return list(dict.fromkeys(found))[:8]
