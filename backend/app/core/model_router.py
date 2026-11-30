import time
import re

from threading import Lock
from typing import Callable

from groq import RateLimitError

from app.core.config import settings
from app.core.exceptions import LLMRateLimitError


class ModelRouter:

    def __init__(self):
        self._cooldowns: dict[str, float] = {}
        self._lock = Lock()

    def is_available(self, model: str) -> bool:

        with self._lock:
            return (
                time.monotonic()
                >= self._cooldowns.get(model, 0)
            )

    def get_cooldown(self, exc: RateLimitError) -> float:

        headers = exc.response.headers

        body = getattr(exc, "body", None)

        message = str(body or exc).lower()

        if "tokens per day" in message or "requests per day" in message:
            return 86400.0

        retry_after = headers.get("retry-after")

        if retry_after:
            try:
                return max(1.0, float(retry_after))
            except ValueError:
                pass

        # Handle Groq messages such as:
        # "Please try again in 2m1.392s."

        match = re.search(
            r"try again in\s+"
            r"(?:(\d+(?:\.\d+)?)h)?"
            r"(?:(\d+(?:\.\d+)?)m)?"
            r"(?:(\d+(?:\.\d+)?)s)?",
            str(exc),
            re.IGNORECASE
        )

        if match and any(match.groups()):

            hours, minutes, seconds = [
                float(value or 0)
                for value in match.groups()
            ]

            return max(
                1.0,
                hours * 3600 + minutes * 60 + seconds
            )

        return settings.llm_cooldown_seconds

    def mark_unavailable(
        self,
        model: str,
        exc: RateLimitError
    ):

        cooldown = self.get_cooldown(exc)

        with self._lock:
            self._cooldowns[model] = max(
                self._cooldowns.get(model, 0),
                time.monotonic() + cooldown
            )

        print(
            f"[router] {model} rate limited. "
            f"Cooldown: {cooldown:.1f}s"
        )

    def invoke(
        self,
        models: list[str],
        operation: Callable
    ):

        wait_budget = max(
            0,
            settings.llm_max_wait_seconds
        )

        total_waited = 0.0

        while True:

            for model in models:

                if not self.is_available(model):
                    continue

                try:

                    return operation(model)

                except RateLimitError as exc:

                    self.mark_unavailable(model, exc)

            # All configured models are unavailable.

            remaining_budget = wait_budget - total_waited

            if remaining_budget <= 0:
                break

            with self._lock:

                now = time.monotonic()

                cooldowns = [
                    max(
                        0.0,
                        self._cooldowns.get(model, now) - now
                    )
                    for model in models
                ]

            if not cooldowns:
                break

            wait_seconds = max(
                0.1,
                min(cooldowns) + 0.1
            )

            if wait_seconds > remaining_budget:
                break

            print(
                f"[model_router] All models cooling down. "
                f"Waiting {wait_seconds:.2f}s before retry."
            )

            time.sleep(wait_seconds)

            total_waited += wait_seconds

        raise LLMRateLimitError(
            "All configured LLM models are temporarily "
            "unavailable due to rate limits. "
            "Please retry the audit later."
        )

model_router = ModelRouter()