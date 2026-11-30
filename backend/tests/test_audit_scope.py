import pytest

from unittest.mock import patch

from app.agents.supervisor import run_supervisor
from app.schemas.agent import SupervisorDecision
from app.schemas.api import AuditRequest


def make_state(mode, completed=None):

    completed = completed or []

    return {
        "audit_mode": mode,
        "objective": "Investigate the repository.",
        "repository_summary": {},
        "completed_agents": completed,
        "agent_results": [],
        "iteration": len(completed),
        "max_iterations": 3
    }


@pytest.mark.parametrize(
    "mode",
    ["security", "architecture", "code_quality"]
)
def test_focused_routing(mode):

    with patch(
        "app.agents.supervisor.get_llm"
    ) as llm:

        result = run_supervisor(make_state(mode))

        assert result["next_agent"] == mode

        llm.assert_not_called()


@pytest.mark.parametrize(
    "mode",
    ["security", "architecture", "code_quality"]
)
def test_focused_audit_finishes(mode):

    with patch(
        "app.agents.supervisor.get_llm"
    ) as llm:

        result = run_supervisor(
            make_state(mode, [mode])
        )

        assert result["next_agent"] == "finish"

        llm.assert_not_called()


def test_comprehensive_cannot_finish_early():

    with patch(
        "app.agents.supervisor.get_llm"
    ) as llm:

        llm.return_value.with_structured_output \
            .return_value.invoke.return_value = (
                SupervisorDecision(
                    next_agent="finish",
                    reason="Finished.",
                    task=""
                )
            )

        result = run_supervisor(
            make_state("comprehensive")
        )

        assert result["next_agent"] == "architecture"


def test_comprehensive_final_specialist():

    with patch(
        "app.agents.supervisor.get_llm"
    ) as llm:

        result = run_supervisor(
            make_state(
                "comprehensive",
                ["architecture", "security"]
            )
        )

        assert result["next_agent"] == "code_quality"

        llm.assert_not_called()


def test_custom_can_finish():

    with patch(
        "app.agents.supervisor.get_llm"
    ) as llm:

        llm.return_value.with_structured_output \
            .return_value.invoke.return_value = (
                SupervisorDecision(
                    next_agent="finish",
                    reason="Objective addressed.",
                    task=""
                )
            )

        result = run_supervisor(
            make_state("custom", ["security"])
        )

        assert result["next_agent"] == "finish"


def test_backward_compatible_request():

    request = AuditRequest(
        repository_id="test-repository"
    )

    assert request.audit_mode == "custom"