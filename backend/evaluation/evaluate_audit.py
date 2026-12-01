import json

from pathlib import Path
from datetime import datetime, timezone

from app.core.config import settings
from app.core.llm import token_tracker
from app.schemas.api import AuditRequest

from app.services.repository_service import (
    prepare_repository,
    get_repository
)

from app.services.audit_service import (
    create_audit,
    execute_audit,
    get_audit
)


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "datasets" / "audit_ground_truth.json"
)

RESULTS_DIR = BASE_DIR / "results"

REPOSITORY_URL = (
    "https://github.com/arthurnate/synveil-audit-fixture"
)


def main():

    ground_truth = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    print("\n--- PREPARING EVALUATION REPOSITORY ---")

    metadata = prepare_repository(REPOSITORY_URL)

    context = get_repository(metadata.repository_id)

    print("\n--- VALIDATING GROUND TRUTH ---")

    available_symbols = {
        (chunk.file_path, chunk.symbol_name)
        for chunk in context.chunks
    }

    for group in [
        "issues",
        "design_concerns",
        "negative_controls"
    ]:

        for item in ground_truth[group]:

            key = (
                item["file_path"],
                item["symbol"]
            )

            if key not in available_symbols:

                raise ValueError(
                    f"Missing ground-truth symbol: {key}"
                )

    print("Ground-truth symbols validated.")

    print("\n--- STARTING COMPREHENSIVE AUDIT ---")

    request = AuditRequest(
        repository_id=metadata.repository_id,
        objective=(
            "Perform a comprehensive repository audit. "
            "Identify security vulnerabilities, architectural "
            "concerns and code quality defects. "
            "Prioritize concrete, actionable findings "
            "supported by source evidence."
        ),
        audit_mode="comprehensive"
    )

    audit = create_audit(request)

    execute_audit(audit.audit_id)

    result = get_audit(audit.audit_id)

    print("\n--- AUDIT RESULTS ---")

    print("Status:", result.status)
    print("Completed agents:", result.completed_agents)
    print("Execution time:", result.execution_time)
    print("Raw findings:", len(result.findings))
    print("Confirmed findings:", len(result.final_findings))

    print("\n--- VERIFICATION DETAILS ---")

    for index, finding in enumerate(
        result.verified_findings,
        start=1
    ):

        original = finding.original_finding
        decision = finding.decision

        print(f"\n#{index}: {original.title}")
        print("Category:", original.category)
        print("Severity:", original.severity)
        print("File:", original.file_path)
        print("Line:", original.line_number)
        print("Verdict:", decision.verdict)
        print("Reason:", decision.reason)
        print("Attempts:", finding.verification_attempts)

    verdicts = [
        finding.decision.verdict
        for finding in result.verified_findings
    ]

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "repository": REPOSITORY_URL,
        "commit_hash": metadata.commit_hash,
        "configured_primary_model": settings.llm_model,
        "retrieval_strategy": settings.retrieval_strategy,

        "ground_truth": ground_truth,

        "metrics": {
            "status": result.status,
            "execution_time_seconds": result.execution_time,
            "completed_agents": result.completed_agents,
            "raw_findings": len(result.findings),
            "confirmed": verdicts.count("confirmed"),
            "rejected": verdicts.count("rejected"),
            "uncertain": verdicts.count("uncertain"),
            "corrected": sum(
                finding.decision.corrected_finding is not None
                for finding in result.verified_findings
            ),
            "verification_attempts": sum(
                finding.verification_attempts
                for finding in result.verified_findings
            ),
            "token_usage": token_tracker.snapshot(),
            "per_model_usage": token_tracker.model_snapshot()
        },

        "audit": result.model_dump(mode="json"),

        "manual_review": {
            "raw_detection_recall": None,
            "verified_recall": None,
            "confirmed_precision": None,
            "false_positive_rejection_rate": None,
            "notes": ""
        }
    }

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        RESULTS_DIR / "audit_evaluation_results.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n--- EVALUATION METRICS ---")

    print(json.dumps(
        report["metrics"],
        indent=2
    ))

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    main()