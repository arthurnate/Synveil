import json
import subprocess
import sys
import time
from pathlib import Path

from app.schemas.analysis import StaticFinding, ScanResult


def scan_security(repository_path: Path) -> ScanResult:

    start = time.perf_counter()
    repository_path = repository_path.resolve()

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-r",
                str(repository_path),
                "-f",
                "json",
                "--ignore-nosec",
                "-q"
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            cwd=Path(__file__).resolve().parents[2]
        )

        if result.returncode not in (0, 1):
            raise RuntimeError(result.stderr)

        data = json.loads(result.stdout)

        if data.get("errors"):
            raise RuntimeError(
                str(data["errors"])
            )

        findings = []

        for issue in data.get("results", []):

            file_path = Path(
                issue["filename"]
            ).resolve().relative_to(repository_path)

            findings.append(
                StaticFinding(
                    tool="bandit",
                    rule_id=issue["test_id"],
                    file_path=file_path.as_posix(),
                    line_number=issue["line_number"],
                    severity=issue["issue_severity"].lower(),
                    confidence=issue["issue_confidence"].lower(),
                    message=issue["issue_text"]
                )
            )

        return ScanResult(
            tool="bandit",
            status="success",
            findings=findings,
            execution_time=time.perf_counter() - start
        )

    except Exception as exc:

        return ScanResult(
            tool="bandit",
            status="error",
            execution_time=time.perf_counter() - start,
            error=str(exc)
        )