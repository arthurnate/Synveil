from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.finding import AuditFinding


AgentName = Literal[
    "architecture",
    "security",
    "code_quality"
]


class SupervisorDecision(BaseModel):

    next_agent: Literal[
        "architecture",
        "security",
        "code_quality",
        "finish"
    ]

    reason: str
    task: str


class AgentResult(BaseModel):

    agent: AgentName

    status: Literal[
        "success",
        "partial",
        "error"
    ]

    summary: str

    findings: list[AuditFinding] = Field(
        default_factory=list
    )

    tool_calls: int = 0
    execution_time: float = 0.0
    error: str | None = None