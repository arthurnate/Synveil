import ast
import hashlib

from app.core.config import settings
from app.schemas.repository import (
    RepositoryFile,
    CodeChunk
)


def create_chunk(
    file: RepositoryFile,
    start_line: int,
    end_line: int,
    chunk_type: str,
    symbol_name: str | None = None
) -> CodeChunk:

    lines = file.content.splitlines()

    content = "\n".join(
        lines[start_line - 1:end_line]
    )

    identifier = (
        f"{file.file_path}:{start_line}:{end_line}"
    )

    chunk_id = hashlib.sha256(
        identifier.encode()
    ).hexdigest()[:16]

    return CodeChunk(
        chunk_id=chunk_id,
        file_path=file.file_path,
        language=(
            "python"
            if file.extension == ".py"
            else file.extension.lstrip(".") or "text"
        ),
        chunk_type=chunk_type,
        symbol_name=symbol_name,
        start_line=start_line,
        end_line=end_line,
        content=content
    )


def split_range(
    file: RepositoryFile,
    start_line: int,
    end_line: int,
    chunk_type: str,
    symbol_name: str | None = None
) -> list[CodeChunk]:

    chunks = []

    chunk_size = settings.max_chunk_lines
    overlap = settings.chunk_overlap_lines

    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk configuration.")

    current = start_line

    while current <= end_line:

        end = min(
            current + chunk_size - 1,
            end_line
        )

        chunk = create_chunk(
            file,
            current,
            end,
            chunk_type,
            symbol_name
        )

        if chunk.content.strip():
            chunks.append(chunk)

        if end == end_line:
            break

        current = end - overlap + 1

    return chunks

def get_node_start(node) -> int:

    start = node.lineno

    decorators = getattr(node, "decorator_list", [])

    if decorators:
        start = min(
            start,
            *[d.lineno for d in decorators]
        )

    return start

def parse_class(
    file: RepositoryFile,
    node: ast.ClassDef,
    parent_name: str | None = None
) -> list[CodeChunk]:

    chunks = []

    class_name = (
        f"{parent_name}.{node.name}"
        if parent_name
        else node.name
    )

    cursor = get_node_start(node)

    for child in node.body:

        if not isinstance(
            child,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef
            )
        ):
            continue

        start = get_node_start(child)
        end = child.end_lineno

        # Preserve class attributes, docstrings
        # and other class-level code.
        if cursor < start:

            chunks.extend(
                split_range(
                    file,
                    cursor,
                    start - 1,
                    "class",
                    class_name
                )
            )

        if isinstance(child, ast.ClassDef):

            # Recursively handle nested classes.
            chunks.extend(
                parse_class(
                    file,
                    child,
                    class_name
                )
            )

        else:

            method_name = (
                f"{class_name}.{child.name}"
            )

            chunks.extend(
                split_range(
                    file,
                    start,
                    end,
                    "method",
                    method_name
                )
            )

        cursor = end + 1

    # Preserve remaining class-level code.
    if cursor <= node.end_lineno:

        chunks.extend(
            split_range(
                file,
                cursor,
                node.end_lineno,
                "class",
                class_name
            )
        )

    return chunks

def parse_python_file(
    file: RepositoryFile
) -> list[CodeChunk]:

    try:
        tree = ast.parse(file.content)

    except (SyntaxError, ValueError, RecursionError):

        return split_range(
            file, 1, file.total_lines, "text"
        )

    chunks = []
    cursor = 1

    for node in tree.body:

        if not isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef
            )
        ):
            continue

        start = get_node_start(node)
        end = node.end_lineno

        # Preserve module-level code.
        if cursor < start:

            chunks.extend(
                split_range(
                    file,
                    cursor,
                    start - 1,
                    "module"
                )
            )

        if isinstance(node, ast.ClassDef):

            chunks.extend(
                parse_class(file, node)
            )

        else:

            chunks.extend(
                split_range(
                    file,
                    start,
                    end,
                    "function",
                    node.name
                )
            )

        cursor = end + 1

    # Preserve remaining module-level code.
    if cursor <= file.total_lines:

        chunks.extend(
            split_range(
                file,
                cursor,
                file.total_lines,
                "module"
            )
        )

    return chunks


def parse_repository(
    files: list[RepositoryFile]
) -> list[CodeChunk]:

    chunks = []

    for file in files:

        if file.extension == ".py":
            chunks.extend(
                parse_python_file(file)
            )

        else:
            chunks.extend(
                split_range(
                    file,
                    1,
                    file.total_lines,
                    "document"
                )
            )

    return chunks