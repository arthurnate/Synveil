from typing import Literal

from pydantic import BaseModel, Field


class AuditFinding(BaseModel):
    title: str = Field(
        description="Short title of the identified issue"
    )

    category: Literal[
        "security",
        "architecture",
        "code_quality"
    ]

    severity: Literal[
        "critical",
        "high",
        "medium",
        "low",
        "info"
    ]

    file_path: str

    line_number: int | None = Field(
        default=None,
        ge=1
    )

    description: str

    recommendation: str


class AuditResult(BaseModel):
    findings: list[AuditFinding]