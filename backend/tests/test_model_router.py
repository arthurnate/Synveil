import httpx
import pytest

from unittest.mock import Mock, patch

from groq import RateLimitError

from app.core.model_router import ModelRouter
from app.core.exceptions import LLMRateLimitError
from app.core.llm import RoutedLLM
from app.schemas.agent import SupervisorDecision

@pytest.fixture(autouse=True)
def disable_real_waiting():

    with patch(
        "app.core.model_router.settings.llm_max_wait_seconds",
        0
    ):
        yield

class FakeClock:

    def __init__(self):

        self.now = 1000.0
        self.sleeps = []

    def monotonic(self):

        return self.now

    def sleep(self, seconds):

        self.sleeps.append(seconds)
        self.now += seconds

def make_rate_limit_error(
    retry_after=120,
    message="Rate limit exceeded"
):

    response = httpx.Response(
        status_code=429,
        headers={
            "retry-after": str(retry_after)
        },
        request=httpx.Request(
            "POST",
            "https://api.groq.com"
        )
    )

    return RateLimitError(
        message=message,
        response=response,
        body={"message": message}
    )

def test_primary_model_success():

    router = ModelRouter()

    operation = Mock(return_value="Success")

    result = router.invoke(
        ["primary", "fallback"],
        operation
    )

    assert result == "Success"

    operation.assert_called_once_with("primary")


def test_automatic_fallback():

    router = ModelRouter()

    operation = Mock(
        side_effect=[
            make_rate_limit_error(),
            "Fallback success"
        ]
    )

    result = router.invoke(
        ["primary", "fallback"],
        operation
    )

    assert result == "Fallback success"
    assert operation.call_count == 2
    assert not router.is_available("primary")


def test_skip_model_on_cooldown():

    router = ModelRouter()

    router.mark_unavailable(
        "primary",
        make_rate_limit_error()
    )

    operation = Mock(return_value="Success")

    router.invoke(
        ["primary", "fallback"],
        operation
    )

    operation.assert_called_once_with("fallback")


def test_all_models_rate_limited():

    router = ModelRouter()

    operation = Mock(
        side_effect=make_rate_limit_error()
    )

    with pytest.raises(LLMRateLimitError):

        router.invoke(
            ["primary", "fallback"],
            operation
        )

    assert operation.call_count == 2


def test_cooldown_expiry():

    router = ModelRouter()

    with patch(
        "app.core.model_router.time.monotonic",
        return_value=1000
    ):

        router.mark_unavailable(
            "primary",
            make_rate_limit_error()
        )

        assert not router.is_available("primary")

    with patch(
        "app.core.model_router.time.monotonic",
        return_value=1121
    ):

        assert router.is_available("primary")


def test_regular_error_does_not_trigger_fallback():

    router = ModelRouter()

    operation = Mock(
        side_effect=ValueError("Invalid request")
    )

    with pytest.raises(ValueError):

        router.invoke(
            ["primary", "fallback"],
            operation
        )

    operation.assert_called_once_with("primary")

def test_tool_binding_preserved_on_fallback():

    router = ModelRouter()

    primary = Mock()
    fallback = Mock()

    primary.bind_tools.return_value.invoke.side_effect = (
        make_rate_limit_error()
    )

    fallback.bind_tools.return_value.invoke.return_value = (
        "Tool response"
    )

    tools = [Mock()]
    messages = ["Investigate the repository"]

    with (
        patch(
            "app.core.llm.model_router",
            router
        ),
        patch(
            "app.core.llm.create_model",
            side_effect=[primary, fallback]
        )
    ):

        llm = RoutedLLM(
            models=["primary", "fallback"],
            temperature=0.1
        ).bind_tools(tools)

        result = llm.invoke(messages)

    assert result == "Tool response"

    primary.bind_tools.assert_called_once_with(tools)
    fallback.bind_tools.assert_called_once_with(tools)

    fallback.bind_tools.return_value.invoke \
        .assert_called_once_with(messages)


def test_structured_output_preserved_on_fallback():

    router = ModelRouter()

    primary = Mock()
    fallback = Mock()

    primary.with_structured_output.return_value \
        .invoke.side_effect = make_rate_limit_error()

    expected = SupervisorDecision(
        next_agent="security",
        reason="Security investigation required.",
        task="Inspect repository vulnerabilities."
    )

    fallback.with_structured_output.return_value \
        .invoke.return_value = expected

    messages = ["Select the next specialist"]

    with (
        patch(
            "app.core.llm.model_router",
            router
        ),
        patch(
            "app.core.llm.create_model",
            side_effect=[primary, fallback]
        )
    ):

        llm = RoutedLLM(
            models=["primary", "fallback"],
            temperature=0.1
        ).with_structured_output(
            SupervisorDecision,
            method="json_schema"
        )

        result = llm.invoke(messages)

    assert result == expected

    for model in [primary, fallback]:

        model.with_structured_output.assert_called_once_with(
            SupervisorDecision,
            method="json_schema"
        )

    fallback.with_structured_output.return_value \
        .invoke.assert_called_once_with(messages)

def test_wait_for_earliest_available_model():

    router = ModelRouter()
    clock = FakeClock()

    operation = Mock(
        side_effect=[
            make_rate_limit_error(16),
            make_rate_limit_error(5),
            make_rate_limit_error(23),
            "Recovered"
        ]
    )

    with (
        patch(
            "app.core.model_router.settings.llm_max_wait_seconds",
            60
        ),
        patch(
            "app.core.model_router.time.monotonic",
            clock.monotonic
        ),
        patch(
            "app.core.model_router.time.sleep",
            clock.sleep
        )
    ):

        result = router.invoke(
            ["primary", "fallback", "third"],
            operation
        )

    assert result == "Recovered"
    assert operation.call_count == 4

    assert operation.call_args.args == ("fallback",)

    assert clock.sleeps == pytest.approx([5.1])


def test_cooldown_exceeds_wait_budget():

    router = ModelRouter()
    clock = FakeClock()

    operation = Mock(
        side_effect=make_rate_limit_error(120)
    )

    with (
        patch(
            "app.core.model_router.settings.llm_max_wait_seconds",
            60
        ),
        patch(
            "app.core.model_router.time.monotonic",
            clock.monotonic
        ),
        patch(
            "app.core.model_router.time.sleep",
            clock.sleep
        )
    ):

        with pytest.raises(LLMRateLimitError):

            router.invoke(
                ["primary", "fallback"],
                operation
            )

    assert operation.call_count == 2
    assert clock.sleeps == []


def test_cumulative_wait_budget():

    router = ModelRouter()
    clock = FakeClock()

    operation = Mock(
        side_effect=make_rate_limit_error(20)
    )

    with (
        patch(
            "app.core.model_router.settings.llm_max_wait_seconds",
            60
        ),
        patch(
            "app.core.model_router.time.monotonic",
            clock.monotonic
        ),
        patch(
            "app.core.model_router.time.sleep",
            clock.sleep
        )
    ):

        with pytest.raises(LLMRateLimitError):

            router.invoke(
                ["primary"],
                operation
            )

    assert operation.call_count == 3

    assert clock.sleeps == pytest.approx(
        [20.1, 20.1]
    )

    assert sum(clock.sleeps) <= 60


@pytest.mark.parametrize(
    "message",
    [
        "Rate limit reached for tokens per day",
        "Rate limit reached for requests per day"
    ]
)
def test_daily_quota_does_not_trigger_wait(message):

    router = ModelRouter()
    clock = FakeClock()

    operation = Mock(
        side_effect=make_rate_limit_error(
            retry_after=5,
            message=message
        )
    )

    with (
        patch(
            "app.core.model_router.settings.llm_max_wait_seconds",
            60
        ),
        patch(
            "app.core.model_router.time.monotonic",
            clock.monotonic
        ),
        patch(
            "app.core.model_router.time.sleep",
            clock.sleep
        )
    ):

        with pytest.raises(LLMRateLimitError):

            router.invoke(
                ["primary", "fallback"],
                operation
            )

        assert not router.is_available("primary")
        assert not router.is_available("fallback")

    assert operation.call_count == 2
    assert clock.sleeps == []