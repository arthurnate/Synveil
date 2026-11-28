from pathlib import Path

from langchain_core.tools import tool

from app.analysis.security import scan_security
from app.analysis.quality import scan_quality


def create_analysis_tools(repository_path: Path):

    scan_cache = {}

    def get_scan(scanner):

        if scanner not in scan_cache:

            result = scanner(repository_path)

            if result.status == "success":
                scan_cache[scanner] = result

            return result

        return scan_cache[scanner]

    def format_result(result, severity, limit):

        limit = max(1, min(limit, 10))

        findings = [
            finding
            for finding in result.findings
            if not severity
            or finding.severity == severity.lower()
        ]

        priority = {
            "critical": 0,
            "high": 1,
            "medium": 2,
            "low": 3,
            "info": 4
        }

        findings.sort(
            key=lambda finding: priority[finding.severity]
        )

        return {
            "tool": result.tool,
            "status": result.status,
            "error": result.error,
            "total_findings": len(result.findings),
            "matching_findings": len(findings),
            "returned_findings": min(len(findings), limit),
            "findings": [
                finding.model_dump()
                for finding in findings[:limit]
            ]
        }

    @tool
    def run_security_scan(
        severity: str = "",
        limit: int = 20
    ) -> dict:
        """Run Bandit security analysis and return
        potential vulnerabilities, optionally filtered
        by severity: high, medium or low."""

        result = get_scan(scan_security)

        return format_result(
            result, severity, limit
        )

    @tool
    def run_quality_scan(
        severity: str = "",
        limit: int = 20
    ) -> dict:
        """Run Ruff code quality analysis and return
        lint violations, optionally filtered by severity."""

        result = get_scan(scan_quality)

        return format_result(
            result, severity, limit
        )

    return [
        run_security_scan,
        run_quality_scan
    ]