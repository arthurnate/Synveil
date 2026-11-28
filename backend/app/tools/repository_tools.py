from collections import Counter

from langchain_core.tools import tool

from app.schemas.repository import (
    RepositoryInfo,
    RepositoryFile,
    CodeChunk
)
from app.retrieval.hybrid_search import HybridRetriever


def create_repository_tools(
    repository: RepositoryInfo,
    files: list[RepositoryFile],
    chunks: list[CodeChunk],
    retriever: HybridRetriever
):

    file_lookup = {
        file.file_path: file
        for file in files
    }

    @tool
    def list_files(
        extension: str = "",
        limit: int = 100
    ) -> dict:
        """List indexed repository files, optionally
        filtered by extension such as .py or .md."""

        limit = max(1, min(limit, 50))

        extension = extension.strip().lower()

        if extension and not extension.startswith("."):
            extension = "." + extension

        matching = [
            {
                "file_path": file.file_path,
                "total_lines": file.total_lines
            }
            for file in files
            if not extension
            or file.extension.lower() == extension
        ]

        return {
            "total_matches": len(matching),
            "files": matching[:limit]
        }

    @tool
    def read_file(
        file_path: str,
        start_line: int = 1,
        end_line: int = 100
    ) -> dict:
        """Read source code from an indexed repository
        file within an inclusive line range."""

        file = file_lookup.get(file_path)

        if file is None:
            return {"error": "File not found in index."}

        lines = file.content.splitlines()

        if start_line < 1 or end_line < start_line:
            return {"error": "Invalid line range."}

        if start_line > len(lines):
            return {"error": "Start line exceeds file length."}

        end_line = min(
            end_line,
            len(lines),
            start_line + 79
        )

        content = "\n".join(
            f"{i + 1}: {lines[i]}"
            for i in range(start_line - 1, end_line)
        )

        return {
            "file_path": file_path,
            "start_line": start_line,
            "end_line": end_line,
            "total_lines": len(lines),
            "content": content
        }

    @tool
    def search_code(
        query: str,
        top_k: int = 5
    ) -> list[dict]:
        """Search repository source code using hybrid
        semantic and keyword retrieval."""

        top_k = max(1, min(top_k, 3))

        results = retriever.search(
            query,
            top_k=top_k
        )

        return [
            {
                "file_path": result.chunk.file_path,
                "symbol": result.chunk.symbol_name,
                "start_line": result.chunk.start_line,
                "end_line": result.chunk.end_line,
                "content": result.chunk.content,
                "score": result.score
            }
            for result in results
        ]

    @tool
    def get_repository_summary() -> dict:
        """Return repository metadata, file statistics
        and indexed code structure."""

        return {
            "repository": (
                f"{repository.owner}/{repository.name}"
            ),
            "commit_hash": repository.commit_hash,
            "total_files": len(files),
            "total_lines": sum(
                file.total_lines for file in files
            ),
            "total_chunks": len(chunks),
            "file_types": dict(Counter(
                file.extension for file in files
            )),
            "chunk_types": dict(Counter(
                chunk.chunk_type for chunk in chunks
            ))
        }

    return [
        list_files,
        read_file,
        search_code,
        get_repository_summary
    ]