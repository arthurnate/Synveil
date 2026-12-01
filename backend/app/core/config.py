from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    groq_api_key: str = Field(default="", repr=False)

    llm_provider: str = "groq"
    llm_model: str = "openai/gpt-oss-20b"
    llm_fallback_models: str = "openai/gpt-oss-120b"
    llm_cooldown_seconds: int = 120
    llm_max_wait_seconds: int = 60
    llm_temperature: float = 0.1
    llm_max_tokens: int = 4096

    # Repository ingestion
    storage_dir: Path = BASE_DIR / "storage"

    max_repository_files: int = 500
    max_file_size_kb: int = 256
    max_chunk_lines: int = 80
    chunk_overlap_lines: int = 10

    # Retrieval configuration
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_batch_size: int = 32

    chroma_dir: Path = BASE_DIR / "storage" / "chroma"

    retrieval_top_k: int = 5
    retrieval_candidate_k: int = 20
    rrf_k: int = 60

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    retrieval_strategy: str = "semantic"
    semantic_weight: float = 0.9
    keyword_weight: float = 0.1

settings = Settings()