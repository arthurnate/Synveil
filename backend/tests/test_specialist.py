from tests.test_agent_tools import setup_tools
##from app.agents.security import run_security_agent
from app.agents.quality import run_quality_agent


def test_specialist():

    tools = setup_tools()

    result = run_quality_agent(
    task=(
        "Investigate meaningful code quality issues in Bottle. "
        "Use Ruff and inspect relevant source code. "
        "Report up to three significant findings."
    ),
    tools=tools
    )

    print("\n--- AGENT RESULT ---")
    print(result.model_dump_json(indent=2))

    assert result.status != "error", result.error

    assert all(
    finding.category == "code_quality"
    for finding in result.findings
    )

    print("\nSpecialist agent checks passed.")


if __name__ == "__main__":
    test_specialist()