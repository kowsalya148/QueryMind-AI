from functools import lru_cache

from langchain_ollama import ChatOllama

from app.core.config import settings


@lru_cache
def get_llm() -> ChatOllama:

    if settings.LLM_PROVIDER.lower() != "ollama":
        raise ValueError("Unsupported LLM provider")

    if not settings.LLM_MODEL:
        raise ValueError("LLM model is not configured")

    return ChatOllama(
        model=settings.LLM_MODEL,
        base_url=settings.LLM_BASE_URL,
        temperature=0,
        num_ctx=2048,
        num_predict=256,
        keep_alive="2m",
        client_kwargs={
            "timeout": settings.LLM_TIMEOUT_SECONDS
        }
    )