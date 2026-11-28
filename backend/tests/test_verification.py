from app.agents.verification import verify_finding
from app.analysis.evidence import EvidenceValidator
from app.schemas.repository import RepositoryFile
from app.schemas.finding import AuditFinding


def test_verification():

    content = (
        "import hashlib\n"
        "\n"
        "def generate_etag(file_metadata):\n"
        "    # Used only for HTTP cache validation\n"
        "    return hashlib.sha1("
        "file_metadata).hexdigest()\n"
        "\n"
        "def authenticate(password):\n"
        "    return password == 'admin123'\n"
    )

    files = [
        RepositoryFile(
            file_path="example.py",
            extension=".py",
            content=content,
            total_lines=len(content.splitlines()),
            size_bytes=len(content.encode("utf-8"))
        )
    ]

    validator = EvidenceValidator(files)

    findings = [

        # Case 1: Likely false positive
        AuditFinding(
            title="Weak SHA1 ETag Generation",
            category="security",
            severity="high",
            file_path="example.py",
            line_number=5,
            description=(
                "SHA1 used for ETag generation "
                "creates a serious security vulnerability."
            ),
            recommendation="Replace SHA1 with SHA256."
        ),

        # Case 2: Genuine security issue
        AuditFinding(
            title="Hardcoded Authentication Password",
            category="security",
            severity="high",
            file_path="example.py",
            line_number=8,
            description=(
                "Authentication relies on a hardcoded "
                "plaintext password."
            ),
            recommendation=(
                "Use secure credential storage and "
                "password hashing."
            )
        ),

        # Case 3: Hallucinated source reference
        AuditFinding(
            title="SQL Injection",
            category="security",
            severity="critical",
            file_path="database.py",
            line_number=25,
            description="Unsanitized SQL query.",
            recommendation="Use parameterized queries."
        )
    ]

    results = []

    for finding in findings:

        print("\n" + "=" * 60)
        print(f"Verifying: {finding.title}")

        result = verify_finding(
            finding,
            validator
        )

        results.append(result)

        print(result.model_dump_json(indent=2))

    # Deterministic checks
    assert len(results) == 3

    assert results[2].decision.verdict == "uncertain"
    assert results[2].verification_attempts == 0

    print("\nVerification pipeline checks passed.")

    # Semantic evaluation
    print("\n--- SEMANTIC EVALUATION ---")

    for result in results:

        print(
            f"{result.original_finding.title}: "
            f"{result.decision.verdict}"
        )


if __name__ == "__main__":
    test_verification()