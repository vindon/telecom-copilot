"""Application configuration (Pydantic Settings)."""
from __future__ import annotations

from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    app_env: str = "development"
    log_level: str = "INFO"

    # LLM
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_temperature: float = 0.2
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-sonnet-20241022"

    # LangSmith
    langchain_tracing_v2: bool = False
    langchain_api_key: str = ""
    langchain_project: str = "telecom-ai-copilot"

    # Vector
    vector_db: Literal["pinecone", "chroma"] = "chroma"
    pinecone_api_key: str = ""
    pinecone_environment: str = "us-east-1-aws"
    pinecone_index_name: str = "telecom-copilot-prod"
    chroma_persist_dir: str = "./data/chroma"

    # Memory
    redis_url: str = "redis://localhost:6379/0"
    database_url: str = "postgresql+asyncpg://telecom:telecom_secure_password_change_in_prod@localhost:5432/telecom_copilot"

    # RAG
    rag_top_k: int = 8
    rag_rerank_top_n: int = 5
    chunk_size: int = 450
    chunk_overlap: int = 50

    # Safety / Limits
    rate_limit_per_minute: int = 60
    pii_masking_enabled: bool = True
    max_conversation_turns: int = 50
    safety_strictness: Literal["low", "medium", "high"] = "medium"

    # Feature flags
    enable_human_escalation: bool = True
    enable_cost_optimization_agent: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
