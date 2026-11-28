from app.analysis.evidence import EvidenceValidator
from app.schemas.repository import RepositoryFile
from app.schemas.finding import AuditFinding


def test_evidence():

    content = (
        "import hashlib\n"
        "\n"
        "def generate_hash(data):\n"
        "    return hashlib.sha1(data).hexdigest()\n"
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

    finding = AuditFinding(
        title="Weak hash algorithm",
        category="security",
        severity="medium",
        file_path="example.py",
        line_number=4,
        description="SHA1 is used for hashing.",
        recommendation="Evaluate whether SHA256 is required."
    )

    # Test 1: Valid source location
    result = validator.validate(finding)

    assert result.valid
    assert result.file_exists
    assert result.line_valid
    assert "hashlib.sha1" in result.source_excerpt

    print("\n--- VALID EVIDENCE ---")
    print(result.model_dump_json(indent=2))

    # Test 2: Nonexistent file
    invalid_file = finding.model_copy(
        update={"file_path": "missing.py"}
    )

    result = validator.validate(invalid_file)

    assert not result.valid
    assert not result.file_exists

    print("\nMissing file check passed.")

    # Test 3: Invalid line number
    invalid_line = finding.model_copy(
        update={"line_number": 999}
    )

    result = validator.validate(invalid_line)

    assert not result.valid
    assert result.line_valid is False

    print("Invalid line check passed.")

    # Test 4: File-level finding
    file_level = finding.model_copy(
        update={"line_number": None}
    )

    result = validator.validate(file_level)

    assert result.valid
    assert result.line_valid is None

    print("File-level finding check passed.")

    print("\nAll evidence validation checks passed.")


if __name__ == "__main__":
    test_evidence()