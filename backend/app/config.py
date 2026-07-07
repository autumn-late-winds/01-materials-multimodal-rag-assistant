from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Materials Multimodal RAG Assistant"
    api_prefix: str = ""
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ]

    data_dir: Path = Path("data")
    upload_dir: Path = Path("data/uploads")
    figure_dir: Path = Path("data/figures")
    metadata_path: Path = Path("data/documents.json")
    local_index_path: Path = Path("data/local_vector_index.json")

    vector_store_provider: str = "local"
    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "materials_multimodal_rag"

    embedding_provider: str = "hash"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384
    openai_api_key: str | None = None
    openai_base_url: str = "https://api.openai.com/v1"
    openai_embedding_model: str = "text-embedding-3-small"

    chat_provider: str = "template"
    chat_model: str = "gpt-4o-mini"
    vlm_provider: str = "placeholder"
    vlm_model: str = "gpt-4o-mini"
    reranker_provider: str = "none"
    reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"

    chunk_size: int = 1100
    chunk_overlap: int = 180
    retrieval_top_k: int = 8

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    def ensure_dirs(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.figure_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_dirs()
    return settings
