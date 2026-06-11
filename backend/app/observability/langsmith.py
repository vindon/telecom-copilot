"""LangSmith observability setup."""
from __future__ import annotations

import os

from app.config import settings


def setup_langsmith():
    if settings.langchain_tracing_v2:
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        if settings.langchain_api_key:
            os.environ["LANGCHAIN_API_KEY"] = settings.langchain_api_key
        if settings.langchain_project:
            os.environ["LANGCHAIN_PROJECT"] = settings.langchain_project
        os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
    # LangGraph + LangChain will automatically use these when present.
