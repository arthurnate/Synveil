import json
import math

from pathlib import Path
from time import perf_counter
from statistics import mean
from datetime import datetime, timezone

from app.core.config import settings
from app.services.repository_service import (
    prepare_repository,
    get_repository
)


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "datasets" / "bottle_retrieval.json"
)

RESULTS_DIR = BASE_DIR / "results"

REPOSITORY_URL = "https://github.com/bottlepy/bottle"

TOP_K = 5


def is_relevant(result, expected_symbols):

    chunk = result.chunk

    return (
        chunk.file_path == "bottle.py"
        and chunk.symbol_name in expected_symbols
    )


def percentile(values, p):

    ordered = sorted(values)

    index = max(
        0,
        math.ceil(len(ordered) * p) - 1
    )

    return ordered[index]


def evaluate_strategy(search, dataset):

    records = []

    for item in dataset:

        start = perf_counter()

        results = search(
            item["query"],
            top_k=TOP_K
        )

        latency_ms = (
            perf_counter() - start
        ) * 1000

        relevant_ranks = [
            rank
            for rank, result in enumerate(
                results,
                start=1
            )
            if is_relevant(
                result,
                item["expected_symbols"]
            )
        ]

        first_rank = (
            relevant_ranks[0]
            if relevant_ranks
            else None
        )

        records.append({
            "id": item["id"],
            "category": item["category"],
            "query": item["query"],
            "expected_symbols": item["expected_symbols"],
            "first_relevant_rank": first_rank,
            "hit_at_1": int(
                first_rank is not None
                and first_rank <= 1
            ),
            "hit_at_3": int(
                first_rank is not None
                and first_rank <= 3
            ),
            "hit_at_5": int(
                first_rank is not None
                and first_rank <= 5
            ),
            "reciprocal_rank": (
                1 / first_rank
                if first_rank
                else 0
            ),
            "latency_ms": latency_ms,
            "results": [
                {
                    "rank": rank,
                    "file_path": result.chunk.file_path,
                    "symbol": result.chunk.symbol_name,
                    "start_line": result.chunk.start_line,
                    "end_line": result.chunk.end_line,
                    "score": result.score
                }
                for rank, result in enumerate(
                    results,
                    start=1
                )
            ]
        })

    latencies = [
        record["latency_ms"]
        for record in records
    ]

    metrics = {
        "queries": len(records),
        "hit_rate_at_1": round(
            mean(r["hit_at_1"] for r in records), 4
        ),
        "hit_rate_at_3": round(
            mean(r["hit_at_3"] for r in records), 4
        ),
        "hit_rate_at_5": round(
            mean(r["hit_at_5"] for r in records), 4
        ),
        "mrr_at_5": round(
            mean(
                r["reciprocal_rank"]
                for r in records
            ), 4
        ),
        "average_latency_ms": round(
            mean(latencies), 3
        ),
        "p95_latency_ms": round(
            percentile(latencies, 0.95), 3
        )
    }

    return {
        "metrics": metrics,
        "records": records
    }


def main():

    dataset = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    print("\n--- PREPARING REPOSITORY ---")

    metadata = prepare_repository(REPOSITORY_URL)

    context = get_repository(
        metadata.repository_id
    )

    retriever = context.retriever

    print("\n--- VALIDATING DATASET ---")

    available_symbols = {
        chunk.symbol_name
        for chunk in context.chunks
        if chunk.file_path == "bottle.py"
    }

    invalid_labels = []

    for item in dataset:

        missing = [
            symbol
            for symbol in item["expected_symbols"]
            if symbol not in available_symbols
        ]

        if missing:
            invalid_labels.append({
                "id": item["id"],
                "missing_symbols": missing
            })

    if invalid_labels:

        print(json.dumps(
            invalid_labels,
            indent=2
        ))

        raise ValueError(
            "Dataset contains missing symbols. "
            "Review the labels before evaluation."
        )

    print(
        f"All {len(dataset)} queries "
        "passed symbol validation."
    )

    strategies = {
        "semantic": retriever.vector_store.search,
        "keyword": retriever.keyword_search.search,

        "hybrid": lambda query, top_k: retriever.search(
            query,
            top_k=top_k,
            strategy="hybrid",
            semantic_weight=0.5,
            keyword_weight=0.5
        ),

        **{
            f"hybrid_{weight}_{100 - weight}": (
                lambda query, top_k, w=weight: retriever.search(
                    query,
                    top_k=top_k,
                    strategy="hybrid",
                    semantic_weight=w / 100,
                    keyword_weight=(100 - w) / 100
                )
            )
            for weight in [90, 80, 70, 60]
        }
    }

    # Warm up each retrieval strategy.
    # Exclude initialization from query latency.
    for search in strategies.values():

        search(
            "Bottle application",
            top_k=TOP_K
        )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "repository": REPOSITORY_URL,
        "commit_hash": metadata.commit_hash,
        "total_chunks": metadata.total_chunks,
        "embedding_model": settings.embedding_model,
        "candidate_k": settings.retrieval_candidate_k,
        "rrf_k": settings.rrf_k,
        "top_k": TOP_K,
        "strategies": {}
    }

    for name, search in strategies.items():

        print(f"\n--- EVALUATING {name.upper()} ---")

        report["strategies"][name] = (
            evaluate_strategy(search, dataset)
        )

    print("\n" + "=" * 80)
    print("RETRIEVAL BENCHMARK RESULTS")
    print("=" * 80)

    print(
        f"{'Strategy':<18}"
        f"{'Hit@1':>10}"
        f"{'Hit@3':>10}"
        f"{'Hit@5':>10}"
        f"{'MRR@5':>10}"
        f"{'Avg ms':>12}"
        f"{'P95 ms':>12}"
    )

    for name, result in report["strategies"].items():

        m = result["metrics"]

        print(
            f"{name:<18}"
            f"{m['hit_rate_at_1']:>10.2%}"
            f"{m['hit_rate_at_3']:>10.2%}"
            f"{m['hit_rate_at_5']:>10.2%}"
            f"{m['mrr_at_5']:>10.4f}"
            f"{m['average_latency_ms']:>12.3f}"
            f"{m['p95_latency_ms']:>12.3f}"
        )

    print("\n--- HYBRID RETRIEVAL MISSES ---")

    hybrid_records = report[
        "strategies"
    ]["hybrid"]["records"]

    for record in hybrid_records:

        if not record["hit_at_5"]:

            print(
                f"{record['id']}: "
                f"{record['query']}"
            )

            print(
                "Expected:",
                record["expected_symbols"]
            )

            print(
                "Retrieved:",
                [
                    result["symbol"]
                    for result in record["results"]
                ]
            )

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        RESULTS_DIR / "bottle_retrieval_results.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()