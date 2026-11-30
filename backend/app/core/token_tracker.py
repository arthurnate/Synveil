from threading import Lock

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult


class TokenTracker(BaseCallbackHandler):

    def __init__(self):
        self.lock = Lock()
        self.reset()

    def reset(self):

        with self.lock:
            self.input_tokens = 0
            self.output_tokens = 0
            self.total_tokens = 0
            self.llm_calls = 0
            self.untracked_calls = 0
            self.model_usage = {}

    def on_llm_end(self, response: LLMResult, **kwargs):

        usage = {}

        for generations in response.generations:

            for generation in generations:

                message = getattr(
                    generation, "message", None
                )

                metadata = getattr(
                    message, "usage_metadata", None
                )

                if metadata:
                    usage = metadata
                    break

            if usage:
                break

        if not usage:

            provider_usage = (
                response.llm_output or {}
            ).get("token_usage", {})

            if provider_usage:
                usage = {
                    "input_tokens": provider_usage.get(
                        "prompt_tokens", 0
                    ),
                    "output_tokens": provider_usage.get(
                        "completion_tokens", 0
                    ),
                    "total_tokens": provider_usage.get(
                        "total_tokens", 0
                    )
                }
        model_name = "unknown"

        for generations in response.generations:
            for generation in generations:

                message = getattr(generation, "message", None)

                metadata = getattr(
                    message, "response_metadata", {}
                ) or {}

                detected_model = (
                    metadata.get("model_name")
                    or metadata.get("model")
                )

                if detected_model:
                    model_name = detected_model
                    break

            if model_name != "unknown":
                break

        if model_name == "unknown":
            model_name = (
                (response.llm_output or {}).get("model_name")
                or "unknown"
            )


        with self.lock:

            self.llm_calls += 1

            model_stats = self.model_usage.setdefault(
                model_name,
                {
                    "llm_calls": 0,
                    "input_tokens": 0,
                    "output_tokens": 0,
                    "total_tokens": 0,
                    "untracked_calls": 0
                }
            )

            model_stats["llm_calls"] += 1

            if not usage:

                self.untracked_calls += 1
                model_stats["untracked_calls"] += 1

                return

            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)

            total_tokens = usage.get(
                "total_tokens",
                input_tokens + output_tokens
            )

            self.input_tokens += input_tokens
            self.output_tokens += output_tokens
            self.total_tokens += total_tokens

            model_stats["input_tokens"] += input_tokens
            model_stats["output_tokens"] += output_tokens
            model_stats["total_tokens"] += total_tokens

    def snapshot(self):

        with self.lock:

            return {
                "llm_calls": self.llm_calls,
                "input_tokens": self.input_tokens,
                "output_tokens": self.output_tokens,
                "total_tokens": self.total_tokens,
                "untracked_calls": self.untracked_calls
            }

    def model_snapshot(self):

        with self.lock:

            return {
                model: stats.copy()
                for model, stats in self.model_usage.items()
            }