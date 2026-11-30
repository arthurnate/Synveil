from langgraph.graph import StateGraph, START, END

from app.agents.state import AuditState
from app.agents.supervisor import run_supervisor
from app.agents.architecture import run_architecture_agent
from app.agents.security import run_security_agent
from app.agents.quality import run_quality_agent

from app.analysis.evidence import EvidenceValidator
from app.retrieval.hybrid_search import HybridRetriever
from app.workflows.verification_node import (
    create_verification_node
)


def create_audit_graph(
    tools: list,
    validator: EvidenceValidator,
    retriever: HybridRetriever
):

    def create_specialist_node(agent_function):

        def node(state: AuditState) -> dict:

            result = agent_function(
                task=state["current_task"],
                tools=tools
            )

            print(
                f"\n[{result.agent}] "
                f"Status: {result.status.upper()} | "
                f"Findings: {len(result.findings)} | "
                f"Duration: {result.execution_time:.2f}s"
            )

            return {
                "completed_agents": [result.agent],
                "findings": result.findings,
                "agent_results": [result],
                "iteration": state["iteration"] + 1,
                "execution_history": [
                    {
                        "agent": result.agent,
                        "status": result.status,
                        "findings_count": len(result.findings),
                        "tool_calls": result.tool_calls,
                        "execution_time": result.execution_time
                    }
                ]
            }

        return node

    def route_next_agent(state: AuditState) -> str:
        return state["next_agent"]

    def finalize(state: AuditState) -> dict:

        results = state["agent_results"]

        if not results:
            status = "partial"
        elif all(r.status == "error" for r in results):
            status = "error"
        elif any(r.status != "success" for r in results):
            status = "partial"
        else:
            status = "completed"

        return {"status": status}

    graph = StateGraph(AuditState)

    graph.add_node("supervisor", run_supervisor)

    graph.add_node(
        "architecture",
        create_specialist_node(run_architecture_agent)
    )

    graph.add_node(
        "security",
        create_specialist_node(run_security_agent)
    )

    graph.add_node(
        "code_quality",
        create_specialist_node(run_quality_agent)
    )

    graph.add_node("finalize", finalize)

    graph.add_edge(START, "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_next_agent,
        {
            "architecture": "architecture",
            "security": "security",
            "code_quality": "code_quality",
            "finish": "verification"
        }
    )

    graph.add_node(
    "verification",
    create_verification_node(
        validator,
        retriever
    )
    )

    for agent in [
        "architecture",
        "security",
        "code_quality"
    ]:
        graph.add_edge(agent, "supervisor")

    graph.add_edge("finalize", END)
    graph.add_edge("verification", "finalize")

    return graph.compile()