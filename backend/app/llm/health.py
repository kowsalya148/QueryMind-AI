import httpx

from app.core.config import settings


class LLMUnavailableError(Exception):
    pass


def check_llm_availability():

    url = f"{settings.LLM_BASE_URL.rstrip('/')}/api/tags"

    response = httpx.get(
        url,
        timeout=5.0
    )

    response.raise_for_status()

    data = response.json()

    available_models = [
        model.get("name")
        for model in data.get("models", [])
    ]

    if settings.LLM_MODEL not in available_models:

        raise LLMUnavailableError(
            "Configured LLM model is not available"
        )

    return {
        "status": "available",
        "provider": settings.LLM_PROVIDER,
        "model": settings.LLM_MODEL
    }