import json
import subprocess
import sys
import time
from pathlib import Path

from app.schemas.analysis import StaticFinding, ScanResult


def get_severity(rule_id: str) -> str:

    if rule_id in {"F821", "F822", "F823"}:
        return "high"

    if rule_id.startswith(("F", "B", "E9")):
        return "medium"

    if rule_id.startswith(("E", "W")):
        return "low"

    return "info"


def scan_quality(repository_path: Path) -> ScanResult:

    start = time.perf_counter()
    repository_path = repository_path.resolve()

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "ruff",
                "check",
                str(repository_path),
                "--output-format", "json",
                "--isolated",
                "--ignore-noqa",
                "--select", "E,F,W,B,SIM"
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

        findings = []

        for issue in data:

            file_path = Path(
                issue["filename"]
            ).resolve().relative_to(repository_path)

            rule_id = issue["code"]

            findings.append(
                StaticFinding(
                    tool="ruff",
                    rule_id=rule_id,
                    file_path=file_path.as_posix(),
                    line_number=issue["location"]["row"],
                    severity=get_severity(rule_id),
                    message=issue["message"]
                )
            )

        return ScanResult(
            tool="ruff",
            status="success",
            findings=findings,
            execution_time=time.perf_counter() - start
        )

    except Exception as exc:

        return ScanResult(
            tool="ruff",
            status="error",
            execution_time=time.perf_counter() - start,
            error=str(exc)
        )