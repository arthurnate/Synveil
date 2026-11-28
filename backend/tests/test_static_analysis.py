from pathlib import Path
from collections import Counter

from app.analysis.security import scan_security
from app.analysis.quality import scan_quality


def test_static_analysis():

    repository_path = Path(
        "storage/repositories/bottlepy_bottle_bab6e650"
    ).resolve()

    assert repository_path.exists()

    scanners = [
        scan_security,
        scan_quality
    ]

    for scanner in scanners:

        print("\n" + "=" * 60)

        result = scanner(repository_path)

        print("Tool:", result.tool)
        print("Status:", result.status)
        print(f"Execution time: {result.execution_time:.2f}s")

        if result.status == "error":
            print("Error:", result.error)

        assert result.status == "success", result.error

        print("Total findings:", len(result.findings))

        print(
            "Severity distribution:",
            dict(Counter(
                finding.severity
                for finding in result.findings
            ))
        )

        print("\nSample findings:")

        for finding in result.findings[:5]:

            print(
                f"\n[{finding.severity.upper()}] "
                f"{finding.rule_id}"
            )

            print(
                f"{finding.file_path}:"
                f"{finding.line_number}"
            )

            print(finding.message)

    print("\nAll static analysis checks passed.")


if __name__ == "__main__":
    test_static_analysis()