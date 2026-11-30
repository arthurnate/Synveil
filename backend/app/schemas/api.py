from pydantic import BaseModel, Field
from typing import Literal
from datetime import datetime

from app.schemas.finding import AuditFinding
from app.schemas.verification import VerifiedFinding


class RepositoryRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)


class RepositoryResponse(BaseModel):
    repository_id: str
    url: str
    owner: str
    name: str
    commit_hash: str
    total_files: int
    total_lines: int
    total_chunks: int
    indexing_time: float
    status: str

AuditMode = Literal[
    "comprehensive",
    "security",
    "architecture",
    "code_quality",
    "custom"
]

class AuditRequest(BaseModel):
    repository_id: str
    audit_mode: AuditMode = "custom"

    objective: str = Field(
        default=(
            "Perform a comprehensive repository audit "
            "covering architecture, security and code quality."
        ),
        min_length=1,
        max_length=2000
    )


class AuditResponse(BaseModel):
    audit_id: str
    repository_id: str
    objective: str
    audit_mode: AuditMode = "custom"

    status: Literal[
        "pending",
        "running",
        "completed",
        "partial",
        "error"
    ]

    created_at: datetime
    completed_at: datetime | None = None
    execution_time: float | None = None

    completed_agents: list[str] = Field(
        default_factory=list
    )

    findings: list[AuditFinding] = Field(
        default_factory=list
    )

    verified_findings: list[VerifiedFinding] = Field(
        default_factory=list
    )

    final_findings: list[AuditFinding] = Field(
        default_factory=list
    )

    verification_summary: dict = Field(
        default_factory=dict
    )

    error: str | None = None

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(
        min_length=1,
        max_length=4000
    )


class ChatRequest(BaseModel):
    repository_id: str

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=6
    )


class ChatSource(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    symbol_name: str | None = None
    content: str
    score: float


class ChatResponse(BaseModel):
    answer: str
    sources: list[ChatSource]
    execution_time: float