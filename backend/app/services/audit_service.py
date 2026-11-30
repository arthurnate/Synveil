import time

from uuid import uuid4
from datetime import datetime, timezone
from threading import Lock

from app.schemas.api import AuditRequest, AuditResponse
from app.services.repository_service import get_repository
from app.workflows.audit_graph import create_audit_graph
from app.services.event_service import emit_event
from app.core.exceptions import LLMProviderError
from app.core.llm import token_tracker


audits: dict[str, AuditResponse] = {}

audit_lock = Lock()


def create_audit(request: AuditRequest) -> AuditResponse:

    # Ensure repository exists.
    get_repository(request.repository_id)

    with audit_lock:

        if any(
            audit.status in {"pending", "running"}
            for audit in audits.values()
        ):
            raise RuntimeError(
                "Another audit is already in progress."
            )

        audit = AuditResponse(
            audit_id=str(uuid4()),
            repository_id=request.repository_id,
            objective=request.objective,
            audit_mode=request.audit_mode,
            status="pending",
            created_at=datetime.now(timezone.utc)
        )

        audits[audit.audit_id] = audit

    return audit.model_copy(deep=True)


def get_audit(audit_id: str) -> AuditResponse:

    with audit_lock:

        audit = audits.get(audit_id)

        if audit is None:
            raise KeyError("Audit not found.")

        return audit.model_copy(deep=True)


def update_audit(audit_id: str, **updates):

    with audit_lock:

        audits[audit_id] = audits[audit_id].model_copy(
            update=updates
        )


def execute_audit(audit_id: str):

    start = time.perf_counter()
    token_tracker.reset()
    result = {}

    update_audit(audit_id, status="running")

    try:

        emit_event(
            audit_id,
            "audit_started",
            {"message": "Repository audit started."}
        )

        audit = get_audit(audit_id)

        context = get_repository(
            audit.repository_id
        )

        tool_map = {
            tool.name: tool
            for tool in context.tools
        }

        repository_summary = tool_map[
            "get_repository_summary"
        ].invoke({})

        graph = create_audit_graph(
            tools=context.tools,
            validator=context.validator,
            retriever=context.retriever
        )

        initial_state = {
            "repository_id": audit.repository_id,
            "objective": audit.objective,
            "repository_summary": repository_summary,
            "next_agent": "",
            "current_task": "",
            "routing_reason": "",
            "completed_agents": [],
            "findings": [],
            "agent_results": [],
            "execution_history": [],
            "verified_findings": [],
            "final_findings": [],
            "verification_summary": {},
            "iteration": 0,
            "max_iterations": 3,
            "status": "running",
            "audit_mode": audit.audit_mode,
        }

        result = initial_state

        for mode, chunk in graph.stream(
            initial_state,
            config={"recursion_limit": 20},
            stream_mode=["updates", "values"]
        ):

            if mode == "values":

                result = chunk
                continue

            for node_name, update in chunk.items():

                if not isinstance(update, dict):
                    continue

                if node_name == "supervisor":

                    emit_event(
                        audit_id,
                        "supervisor_decision",
                        {
                            "next_agent": update.get(
                                "next_agent"
                            ),
                            "reason": update.get(
                                "routing_reason"
                            ),
                            "task": update.get(
                                "current_task"
                            )
                        }
                    )

                elif node_name in {
                    "architecture",
                    "security",
                    "code_quality"
                }:

                    emit_event(
                        audit_id,
                        "agent_completed",
                        {
                            "agent": node_name,
                            "findings_count": len(
                                update.get("findings", [])
                            )
                        }
                    )

                elif node_name == "verification":

                    emit_event(
                        audit_id,
                        "verification_completed",
                        update.get(
                            "verification_summary", {}
                        )
                    )

        update_audit(
            audit_id,
            status=result["status"],
            completed_agents=result["completed_agents"],
            findings=result["findings"],
            verified_findings=result["verified_findings"],
            final_findings=result["final_findings"],
            verification_summary=result["verification_summary"],
            execution_time=round(
                time.perf_counter() - start, 2
            ),
            completed_at=datetime.now(timezone.utc)
        )

        emit_event(
            audit_id,
            "audit_completed",
            {
                "status": result["status"],
                "total_findings": len(
                    result["findings"]
                ),
                "confirmed_findings": len(
                    result["final_findings"]
                )
            }
        )

    except Exception as exc:

        print(f"[audit] Execution failed: {exc}")

        message = (
            str(exc)
            if isinstance(exc, LLMProviderError)
            else "Audit execution failed."
        )

        update_audit(
            audit_id,
            status="error",
            error=message,
            completed_agents=result.get(
                "completed_agents", []
            ),
            findings=result.get(
                "findings", []
            ),
            verified_findings=result.get(
                "verified_findings", []
            ),
            final_findings=result.get(
                "final_findings", []
            ),
            verification_summary=result.get(
                "verification_summary", {}
            ),
            execution_time=round(
                time.perf_counter() - start, 2
            ),
            completed_at=datetime.now(timezone.utc)
        )

        emit_event(
            audit_id,
            "audit_failed",
            {"message": message}
        )

    finally:

        usage = token_tracker.snapshot()

        print("\n" + "=" * 45)
        print("AUDIT TOKEN USAGE")
        print("=" * 45)

        for key, value in usage.items():
            print(f"{key}: {value:,}")

        print("=" * 45)
        print("\nPER-MODEL TOKEN USAGE")
        print("=" * 45)

        for model, stats in token_tracker.model_snapshot().items():

            print(f"\nModel: {model}")

            for key, value in stats.items():
                print(f"  {key}: {value:,}")

        print("=" * 45)