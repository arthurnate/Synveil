from typing import Literal

from pydantic import BaseModel, Field


class StaticFinding(BaseModel):

    tool: Literal["bandit", "ruff"]
    rule_id: str
    file_path: str
    line_number: int = Field(ge=1)

    severity: Literal[
        "critical", "high", "medium", "low", "info"
    ]

    message: str
    confidence: str | None = None


class ScanResult(BaseModel):

    tool: Literal["bandit", "ruff"]

    status: Literal["success", "error"]

    findings: list[StaticFinding] = Field(
        default_factory=list
    )

    execution_time: float = 0.0
    error: str | None = None