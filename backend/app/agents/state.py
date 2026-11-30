import operator

from typing import Annotated, TypedDict

from app.schemas.finding import AuditFinding
from app.schemas.agent import AgentResult
from app.schemas.verification import VerifiedFinding
from app.schemas.api import AuditMode

class AuditState(TypedDict):

    repository_id: str

    objective: str

    audit_mode: AuditMode

    repository_summary: dict

    next_agent: str

    current_task: str

    routing_reason: str

    completed_agents: Annotated[
        list[str],
        operator.add
    ]

    findings: Annotated[
        list[AuditFinding],
        operator.add
    ]

    agent_results: Annotated[
        list[AgentResult],
        operator.add
    ]

    execution_history: Annotated[
        list[dict],
        operator.add
    ]

    iteration: int

    max_iterations: int

    status: str

    verified_findings: list[VerifiedFinding]
    final_findings: list[AuditFinding]
    verification_summary: dict