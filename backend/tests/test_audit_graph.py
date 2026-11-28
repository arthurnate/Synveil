import time

from tests.test_agent_tools import setup_tools
from app.workflows.audit_graph import create_audit_graph
from app.analysis.evidence import EvidenceValidator


def test_audit_graph():

    tools, files, retriever = setup_tools(
        return_context=True
    )

    validator = EvidenceValidator(files)

    tool_map = {
        tool.name: tool
        for tool in tools
    }

    repository_summary = tool_map[
        "get_repository_summary"
    ].invoke({})

    graph = create_audit_graph(
    tools=tools,
    validator=validator,
    retriever=retriever
    )

    initial_state = {
        "repository_id": (
            repository_summary["repository"]
            + ":"
            + repository_summary["commit_hash"]
        ),
        "objective": (
            "Perform a comprehensive repository audit covering "
            "architecture, security and code quality. "
            "Prioritize meaningful issues and report up to "
            "three findings per specialist."
        ),
        "repository_summary": repository_summary,
        "next_agent": "",
        "current_task": "",
        "routing_reason": "",
        "completed_agents": [],
        "findings": [],
        "agent_results": [],
        "execution_history": [],
        "iteration": 0,
        "max_iterations": 3,
        "status": "running",
        "verified_findings": [],
        "final_findings": [],
        "verification_summary": {},
    }

    start = time.perf_counter()

    result = graph.invoke(
        initial_state,
        config={"recursion_limit": 20}
    )

    print("\n" + "=" * 60)
    print("FINAL AUDIT RESULT")
    print("=" * 60)

    print("Status:", result["status"])
    print("Agents:", result["completed_agents"])
    print("Total findings:", len(result["findings"]))
    print("Execution time:", time.perf_counter() - start)

    for agent_result in result["agent_results"]:

        print("\n" + "-" * 60)
        print(agent_result.model_dump_json(indent=2))

    print("\n--- EXECUTION HISTORY ---")

    for event in result["execution_history"]:
        print(event)

    assert result["iteration"] <= 3

    assert len(result["completed_agents"]) == len(
        set(result["completed_agents"])
    )

    assert set(result["completed_agents"]) == {
        "architecture",
        "security",
        "code_quality"
    }

    assert all(
        r.status != "error"
        for r in result["agent_results"]
    )

    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)

    print(result["verification_summary"])

    for item in result["verified_findings"]:

        print(
            f"\n{item.original_finding.title}"
            f"\nVerdict: {item.decision.verdict}"
            f"\nConfidence: {item.decision.confidence}"
            f"\nReason: {item.decision.reason}"
            f"\nAttempts: {item.verification_attempts}"
        )


    print("\n--- FINAL CONFIRMED FINDINGS ---")
    
    for finding in result["final_findings"]:
    
        print(finding.model_dump_json(indent=2))
    
    
        assert len(result["verified_findings"]) == len(
            result["findings"]
        )
    
        assert len(result["final_findings"]) == (
            result["verification_summary"]["confirmed"]
        )
    
        assert all(
            item.verification_attempts <= 2
            for item in result["verified_findings"]
        )
    
        assert sum(
            result["verification_summary"][key]
            for key in ["confirmed", "rejected", "uncertain"]
        ) == len(result["findings"])
    
        print("\nVerification workflow checks passed.")

        print("\nMulti-agent workflow checks passed.")


      


if __name__ == "__main__":
    test_audit_graph()