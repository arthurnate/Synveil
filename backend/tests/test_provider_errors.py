import httpx
import pytest

from groq import RateLimitError

from app.core.exceptions import (
    LLMRateLimitError,
    raise_if_provider_error
)

from unittest.mock import patch, MagicMock

from app.schemas.api import AuditRequest
from app.services import audit_service


def create_rate_limit_error(message: str):

    body = {
        "error": {
            "message": message,
            "type": "tokens",
            "code": "rate_limit_exceeded"
        }
    }

    response = httpx.Response(
        status_code=429,
        request=httpx.Request(
            "POST",
            "https://api.groq.com/openai/v1/chat/completions"
        ),
        json=body
    )

    return RateLimitError(
        message=message,
        response=response,
        body=body
    )


def test_daily_token_limit():

    error = create_rate_limit_error(
        "Rate limit reached on tokens per day (TPD)"
    )

    with pytest.raises(
        LLMRateLimitError,
        match="daily token quota"
    ):
        raise_if_provider_error(error)


def test_temporary_rate_limit():

    error = create_rate_limit_error(
        "Rate limit reached on tokens per minute (TPM)"
    )

    with pytest.raises(
        LLMRateLimitError,
        match="temporarily rate limited"
    ):
        raise_if_provider_error(error)


def test_regular_error():

    raise_if_provider_error(
        ValueError("Ordinary application error")
    )


def test_provider_error_propagation():

    with pytest.raises(LLMRateLimitError):
        raise_if_provider_error(
            LLMRateLimitError("Provider unavailable")
        )

def test_audit_stops_on_rate_limit():

    repository = MagicMock()

    summary_tool = MagicMock()
    summary_tool.name = "get_repository_summary"
    summary_tool.invoke.return_value = {}

    repository.tools = [summary_tool]

    with (
        patch.dict(audit_service.audits, {}, clear=True),
        patch.object(
            audit_service,
            "get_repository",
            return_value=repository
        ),
        patch.object(
            audit_service,
            "create_audit_graph"
        ) as mock_graph,
        patch.object(
            audit_service,
            "emit_event"
        ) as mock_emit
    ):

        mock_graph.return_value.stream.side_effect = (
            LLMRateLimitError(
                "The AI provider's daily token quota "
                "has been exhausted."
            )
        )

        audit = audit_service.create_audit(
            AuditRequest(
                repository_id="test-repository",
                objective="Comprehensive audit"
            )
        )

        audit_service.execute_audit(audit.audit_id)

        result = audit_service.get_audit(audit.audit_id)

        assert result.status == "error"
        assert "daily token quota" in result.error
        assert result.completed_at is not None
        assert result.execution_time is not None

        event_types = [
            call.args[1]
            for call in mock_emit.call_args_list
        ]

        assert "audit_started" in event_types
        assert "audit_failed" in event_types
        assert "audit_completed" not in event_types