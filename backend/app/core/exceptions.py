from groq import RateLimitError


class LLMProviderError(RuntimeError):
    """Fatal LLM provider failure."""


class LLMRateLimitError(LLMProviderError):
    """LLM provider rate limit exceeded."""


def raise_if_provider_error(exc: Exception):

    if isinstance(exc, LLMProviderError):
        raise exc

    if isinstance(exc, RateLimitError):

        body = exc.body or {}

        error = (
            body.get("error", body)
            if isinstance(body, dict)
            else {}
        )

        message = str(error.get("message", str(exc)))

        if "tokens per day" in message.lower():
            user_message = (
                "The AI provider's daily token quota has been "
                "exhausted. Please retry after the quota resets."
            )
        else:
            user_message = (
                "The AI provider is temporarily rate limited. "
                "Please wait before starting another audit."
            )

        raise LLMRateLimitError(user_message) from exc