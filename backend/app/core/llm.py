from langchain_groq import ChatGroq

from app.core.config import settings
from app.core.model_router import model_router
from app.core.token_tracker import TokenTracker


token_tracker = TokenTracker()


def create_model(
    model: str,
    temperature: float
):

    if not settings.groq_api_key:
        raise ValueError(
            "GROQ_API_KEY is not configured."
        )

    options = {
        "api_key": settings.groq_api_key,
        "model": model,
        "temperature": temperature,
        "max_tokens": settings.llm_max_tokens,
        "max_retries": 0,
        "timeout": 60,
        "callbacks": [token_tracker]
    }

    if model.startswith("openai/gpt-oss"):
        options["reasoning_effort"] = "low"

    return ChatGroq(**options)


class RoutedLLM:

    def __init__(
        self,
        models: list[str],
        temperature: float,
        transformations: tuple = ()
    ):

        self.models = models
        self.temperature = temperature
        self.transformations = transformations

    def bind_tools(self, tools, **kwargs):

        return RoutedLLM(
            models=self.models,
            temperature=self.temperature,
            transformations=self.transformations + (
                ("bind_tools", (tools,), kwargs),
            )
        )

    def with_structured_output(
        self,
        schema,
        **kwargs
    ):

        return RoutedLLM(
            models=self.models,
            temperature=self.temperature,
            transformations=self.transformations + (
                (
                    "with_structured_output",
                    (schema,),
                    kwargs
                ),
            )
        )

    def invoke(self, messages, **kwargs):

        def operation(model_name):

            llm = create_model(
                model=model_name,
                temperature=self.temperature
            )

            for method, args, options in self.transformations:

                llm = getattr(llm, method)(
                    *args,
                    **options
                )

            return llm.invoke(messages, **kwargs)

        return model_router.invoke(
            models=self.models,
            operation=operation
        )


def get_llm(
    model: str | None = None,
    provider: str | None = None,
    temperature: float | None = None
) -> RoutedLLM:

    selected_provider = provider or settings.llm_provider

    if selected_provider != "groq":

        raise ValueError(
            f"Unsupported LLM provider: {selected_provider}"
        )

    selected_temperature = (
        temperature
        if temperature is not None
        else settings.llm_temperature
    )

    if model is not None:

        # Explicit model selection for testing
        # and benchmarking.
        models = [model]

    else:

        fallbacks = [
            item.strip()
            for item in settings.llm_fallback_models.split(",")
            if item.strip()
        ]

        models = list(dict.fromkeys([
            settings.llm_model,
            *fallbacks
        ]))

    return RoutedLLM(
        models=models,
        temperature=selected_temperature
    )