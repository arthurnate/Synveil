from app.schemas.finding import AuditFinding
from app.schemas.repository import RepositoryFile
from app.schemas.verification import EvidenceValidation


class EvidenceValidator:

    def __init__(
        self,
        files: list[RepositoryFile]
    ):

        self.file_lookup = {
            file.file_path: file
            for file in files
        }

    def validate(
        self,
        finding: AuditFinding,
        context_lines: int = 15
    ) -> EvidenceValidation:

        file_path = finding.file_path.replace("\\", "/")

        file = self.file_lookup.get(file_path)

        # Check 1: Does the cited file exist?
        if file is None:

            return EvidenceValidation(
                valid=False,
                file_exists=False,
                reason="Referenced file does not exist."
            )

        lines = file.content.splitlines()

        # Check 2: Is a line number provided?
        if finding.line_number is None:

            return EvidenceValidation(
                valid=True,
                file_exists=True,
                line_valid=None,
                reason=(
                    "File exists, but no specific "
                    "line number was provided."
                )
            )

        # Check 3: Is the line number valid?
        line_number = finding.line_number

        if not 1 <= line_number <= len(lines):

            return EvidenceValidation(
                valid=False,
                file_exists=True,
                line_valid=False,
                reason=(
                    f"Line {line_number} is outside "
                    f"the file's {len(lines)} lines."
                )
            )

        # Extract surrounding source code.
        context_lines = max(0, min(context_lines, 40))

        start_line = max(
            1,
            line_number - context_lines
        )

        end_line = min(
            len(lines),
            line_number + context_lines
        )

        excerpt = "\n".join(
            f"{i}: {lines[i - 1]}"
            for i in range(start_line, end_line + 1)
        )

        return EvidenceValidation(
            valid=True,
            file_exists=True,
            line_valid=True,
            reason="Referenced source location exists.",
            source_excerpt=excerpt,
            start_line=start_line,
            end_line=end_line
        )