from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.finding import AuditFinding


class EvidenceValidation(BaseModel):

    valid: bool
    file_exists: bool
    line_valid: bool | None = None
    reason: str

    source_excerpt: str | None = None
    start_line: int | None = None
    end_line: int | None = None


class VerificationDecision(BaseModel):

    verdict: Literal[
        "confirmed",
        "rejected",
        "uncertain"
    ]

    confidence: Literal[
        "high",
        "medium",
        "low"
    ]

    reason: str

    corrected_finding: AuditFinding | None = None


class VerifiedFinding(BaseModel):

    original_finding: AuditFinding
    evidence: EvidenceValidation
    decision: VerificationDecision

    verification_attempts: int = Field(
        default=1,
        ge=0
    )

    additional_evidence: list[dict] = Field(
    default_factory=list
    )