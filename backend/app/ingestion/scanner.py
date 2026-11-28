import os
from pathlib import Path

from app.core.config import settings
from app.schemas.repository import RepositoryFile


SUPPORTED_EXTENSIONS = {
    ".py",
    ".md",
    ".txt",
    ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".rst"
}


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox"
}


SUPPORTED_FILENAMES = {
    "Dockerfile",
    "Makefile",
    "LICENSE"
}


def scan_repository(
    repository_path: Path
) -> list[RepositoryFile]:

    files: list[RepositoryFile] = []

    max_bytes = settings.max_file_size_kb * 1024

    for root, directories, filenames in os.walk(
        repository_path,
        followlinks=False
    ):

        directories[:] = sorted(
            directory
            for directory in directories
            if directory not in IGNORED_DIRECTORIES
            and not (Path(root) / directory).is_symlink()
        )

        for filename in sorted(filenames):

            path = Path(root) / filename

            if path.is_symlink() or not path.is_file():
                continue

            if filename.startswith(".env"):
                continue

            extension = path.suffix.lower()

            if (
                extension not in SUPPORTED_EXTENSIONS
                and filename not in SUPPORTED_FILENAMES
            ):
                continue

            try:
                size_bytes = path.stat().st_size

                if size_bytes > max_bytes:
                    continue

                content = path.read_text(
                    encoding="utf-8"
                )

            except (OSError, UnicodeDecodeError):
                continue

            if not content.strip():
                continue

            relative_path = path.relative_to(
                repository_path
            ).as_posix()

            files.append(
                RepositoryFile(
                    file_path=relative_path,
                    extension=extension,
                    content=content,
                    total_lines=len(
                        content.splitlines()
                    ),
                    size_bytes=size_bytes
                )
            )

            if len(files) >= settings.max_repository_files:
                return files

    return files