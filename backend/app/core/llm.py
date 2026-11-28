from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq

from app.core.config import settings


def get_llm(
    model: str | None = None,
    provider: str | None = None,
    temperature: float | None = None,
) -> BaseChatModel:

    selected_provider = provider or settings.llm_provider
    selected_model = model or settings.llm_model

    selected_temperature = (
        temperature
        if temperature is not None
        else settings.llm_temperature
    )

    if selected_provider == "groq":

        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        return ChatGroq(
            api_key=settings.groq_api_key,
            model=selected_model,
            temperature=selected_temperature,
            max_tokens=settings.llm_max_tokens,
            max_retries=2,
            timeout=60,
            reasoning_effort="low",
        )

    raise ValueError(
        f"Unsupported LLM provider: {selected_provider}"
    )