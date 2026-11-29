import time

from dataclasses import dataclass

from app.core.config import settings
from app.schemas.repository import (
    RepositoryInfo,
    RepositoryFile,
    CodeChunk
)
from app.schemas.api import RepositoryResponse

from app.ingestion.repository import clone_repository
from app.ingestion.scanner import scan_repository
from app.ingestion.parser import parse_repository

from app.retrieval.hybrid_search import HybridRetriever
from app.analysis.evidence import EvidenceValidator

from app.tools.repository_tools import create_repository_tools
from app.tools.analysis_tools import create_analysis_tools


@dataclass
class RepositoryContext:

    repository_id: str
    repository: RepositoryInfo
    files: list[RepositoryFile]
    chunks: list[CodeChunk]
    retriever: HybridRetriever
    validator: EvidenceValidator
    tools: list
    metadata: RepositoryResponse


# In-memory repository registry
repositories: dict[str, RepositoryContext] = {}


def prepare_repository(url: str) -> RepositoryResponse:

    start = time.perf_counter()

    print(f"[repository] Cloning {url}")

    repository = clone_repository(url)

    repository_id = (
        f"{repository.owner}/{repository.name}:"
        f"{repository.commit_hash}:"
        f"{settings.embedding_model}:fastembed-v2"
    )

    print("[repository] Scanning files")

    files = scan_repository(repository.local_path)

    if not files:
        raise ValueError("No supported files found.")

    print("[repository] Parsing code")

    chunks = parse_repository(files)

    if not chunks:
        raise ValueError("No indexable chunks found.")

    retriever = HybridRetriever(
        repository_id,
        chunks
    )

    indexed_ids = set(
        retriever.vector_store.collection.get(
            include=[]
        )["ids"]
    )

    expected_ids = {
        chunk.chunk_id for chunk in chunks
    }

    if indexed_ids != expected_ids:

        print("[repository] Indexing chunks")

        retriever.vector_store.reset()
        retriever.index(chunks)

    else:

        print("[repository] Reusing existing index")

    validator = EvidenceValidator(files)

    tools = (
        create_repository_tools(
            repository,
            files,
            chunks,
            retriever
        )
        + create_analysis_tools(
            repository.local_path
        )
    )

    metadata = RepositoryResponse(
        repository_id=repository_id,
        url=repository.url,
        owner=repository.owner,
        name=repository.name,
        commit_hash=repository.commit_hash,
        total_files=len(files),
        total_lines=sum(
            file.total_lines for file in files
        ),
        total_chunks=len(chunks),
        indexing_time=round(
            time.perf_counter() - start, 2
        ),
        status="ready"
    )

    repositories[repository_id] = RepositoryContext(
        repository_id=repository_id,
        repository=repository,
        files=files,
        chunks=chunks,
        retriever=retriever,
        validator=validator,
        tools=tools,
        metadata=metadata
    )

    print("[repository] Repository ready")

    return metadata


def get_repository(
    repository_id: str
) -> RepositoryContext:

    context = repositories.get(repository_id)

    if context is None:
        raise KeyError("Repository not found.")

    return context


def list_repositories() -> list[RepositoryResponse]:

    return [
        context.metadata
        for context in repositories.values()
    ]