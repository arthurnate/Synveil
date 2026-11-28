from time import perf_counter

from git import Repo

from app.core.config import settings
from app.ingestion.scanner import scan_repository
from app.ingestion.parser import parse_repository
from app.retrieval.hybrid_search import HybridRetriever


def test_retrieval():

    repository_path = (
        settings.storage_dir
        / "repositories"
        / "bottlepy_bottle_bab6e650"
    )

    assert repository_path.exists(), (
        "Repository not found"
    )

    commit_hash = Repo(
        str(repository_path)
    ).head.commit.hexsha

    files = scan_repository(repository_path)

    chunks = parse_repository(files)

    from collections import Counter

    print("\n--- CHUNK STATISTICS ---")
    print("Total chunks:", len(chunks))

    print(
        "Chunk types:",
        dict(Counter(
            chunk.chunk_type for chunk in chunks
        ))
    )

    repository_id = (
        f"bottlepy/bottle:{commit_hash}:"
        f"{settings.embedding_model}:fastembed-v2"
    )

    print("\n--- INITIALIZING RETRIEVER ---")

    retriever = HybridRetriever(
        repository_id=repository_id,
        chunks=chunks
    )

    start = perf_counter()

    indexed_ids = set(
    retriever.vector_store.collection.get(
        include=[]
    )["ids"]
)

    expected_ids = {
        chunk.chunk_id for chunk in chunks
    }

    if indexed_ids != expected_ids:

        print("Index mismatch detected. Rebuilding...")

        retriever.vector_store.reset()
        retriever.index(chunks)

    else:

        print("Using existing vector index.")

    print(
        f"Index initialization: "
        f"{perf_counter() - start:.2f}s"
    )

    queries = [
        "How does Bottle validate signed cookies?",
        "_wsgi_recode",
        "How are HTTP routes registered?",
        "How does the application handle HTTP errors?"
    ]

    chunk_lookup = {
        chunk.chunk_id: chunk
        for chunk in chunks
    }

    for query in queries:

        print("\n" + "=" * 60)
        print("QUERY:", query)

        start = perf_counter()

        results = retriever.search(
            query,
            top_k=5
        )

        elapsed = perf_counter() - start

        print(f"Retrieval time: {elapsed:.3f}s")

        assert results, "No results returned"

        for rank, result in enumerate(
            results,
            start=1
        ):

            chunk = result.chunk

            assert chunk.chunk_id in chunk_lookup

            assert (
                chunk.content
                == chunk_lookup[chunk.chunk_id].content
            )

            print(
                f"\n#{rank} | "
                f"Score: {result.score:.5f}"
            )

            print(
                f"File: {chunk.file_path} | "
                f"Lines: {chunk.start_line}-{chunk.end_line}"
            )

            print("Symbol:", chunk.symbol_name)

            print(
                "Semantic rank:",
                result.semantic_rank
            )

            print(
                "Keyword rank:",
                result.keyword_rank
            )

            print(
                "Preview:",
                chunk.content[:250]
            )

        if query == "_wsgi_recode":

            assert any(
                result.chunk.symbol_name == "_wsgi_recode"
                for result in results
            ), "Exact identifier retrieval failed"

    print("\nAll retrieval checks passed.")


if __name__ == "__main__":
    test_retrieval()