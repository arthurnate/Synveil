from pathlib import Path

from pydantic import BaseModel


class RepositoryInfo(BaseModel):
    url: str
    owner: str
    name: str
    local_path: Path
    commit_hash: str


class RepositoryFile(BaseModel):
    file_path: str
    extension: str
    content: str
    total_lines: int
    size_bytes: int


class CodeChunk(BaseModel):
    chunk_id: str
    file_path: str
    language: str

    chunk_type: str
    symbol_name: str | None = None

    start_line: int
    end_line: int

    content: str