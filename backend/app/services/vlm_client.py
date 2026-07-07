import logging

logger = logging.getLogger(__name__)


class VlmClient:
    def __init__(self, provider: str = "placeholder"):
        self.provider = provider

    def summarize_figure(self, image_path: str | None, caption: str | None) -> str:
        if self.provider == "placeholder":
            caption_text = caption or "No detected caption."
            return (
                "Placeholder figure summary because no VLM provider is configured. "
                f"Available caption/page evidence: {caption_text}"
            )
        logger.warning("Configured VLM provider %s is not implemented in this MVP", self.provider)
        return "VLM summary unavailable; using detected caption as figure evidence. " + (caption or "")
