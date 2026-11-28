from pathlib import Path

from git import Repo

from app.core.config import settings
from app.schemas.repository import RepositoryInfo
from app.ingestion.scanner import scan_repository
from app.ingestion.parser import parse_repository
from app.retrieval.hybrid_search import HybridRetriever
from app.tools.repository_tools import create_repository_tools
from app.tools.analysis_tools import create_analysis_tools


def setup_tools(return_context=False):

    repository_path = Path(
        "storage/repositories/bottlepy_bottle_bab6e650"
    ).resolve()

    commit_hash = Repo(repository_path).head.commit.hexsha

    repository = RepositoryInfo(
        url="https://github.com/bottlepy/bottle",
        owner="bottlepy",
        name="bottle",
        local_path=repository_path,
        commit_hash=commit_hash
    )

    files = scan_repository(repository_path)
    chunks = parse_repository(files)

    repository_id = (
        f"bottlepy/bottle:{commit_hash}:"
        f"{settings.embedding_model}:fastembed-v2"
    )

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
        retriever.vector_store.reset()
        retriever.index(chunks)

    tools = (
        create_repository_tools(
            repository,
            files,
            chunks,
            retriever
        )
        + create_analysis_tools(repository_path)
    )


    if return_context:
        return tools, files, retriever

    return tools


def test_agent_tools():

    tools = setup_tools()

    tool_map = {
        tool.name: tool
        for tool in tools
    }

    test_cases = [
        ("get_repository_summary", {}),
        ("list_files", {
            "extension": ".py",
            "limit": 5
        }),
        ("read_file", {
            "file_path": "bottle.py",
            "start_line": 1170,
            "end_line": 1195
        }),
        ("search_code", {
            "query": "_wsgi_recode",
            "top_k": 2
        }),
        ("run_security_scan", {
            "severity": "high",
            "limit": 3
        }),
        ("run_quality_scan", {
            "severity": "medium",
            "limit": 3
        })
    ]

    for name, arguments in test_cases:

        print("\n" + "=" * 60)
        print("TOOL:", name)

        result = tool_map[name].invoke(arguments)

        assert result is not None

        if isinstance(result, dict):
            assert not result.get("error"), result

        print(result)

    # Ensure arbitrary filesystem access is rejected.
    result = tool_map["read_file"].invoke({
        "file_path": "../../.env"
    })

    assert "error" in result

    print("\nAll agent tool checks passed.")


if __name__ == "__main__":
    test_agent_tools()