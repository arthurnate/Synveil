import json
import re
import math

from pathlib import Path
from statistics import mean
from datetime import datetime, timezone

from app.core.config import settings

from app.schemas.api import ChatRequest

from app.services.repository_service import (
    prepare_repository,
    get_repository
)

from app.services.chat_service import (
    chat_with_repository,
    validate_citations
)


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = (
    BASE_DIR / "datasets" / "bottle_chat.json"
)

RESULTS_DIR = BASE_DIR / "results"

REPOSITORY_URL = "https://github.com/bottlepy/bottle"


def main():

    dataset = json.loads(
        DATASET_PATH.read_text(encoding="utf-8")
    )

    metadata = prepare_repository(REPOSITORY_URL)

    context = get_repository(metadata.repository_id)

    available_symbols = {
        chunk.symbol_name
        for chunk in context.chunks
        if chunk.file_path == "bottle.py"
    }

    for item in dataset:

        missing = set(
            item["expected_symbols"]
        ) - available_symbols

        if missing:
            raise ValueError(
                f"{item['id']}: Missing symbols {missing}"
            )

    records = []

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        RESULTS_DIR / "bottle_chat_results.json"
    )

    report = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "repository": REPOSITORY_URL,
        "commit_hash": metadata.commit_hash,
        "retrieval_strategy": settings.retrieval_strategy,
        "configured_primary_model": settings.llm_model,
        "records": records
    }

    for item in dataset:

        print("\n" + "=" * 70)
        print(item["id"], item["category"])
        print("Question:", item["question"])

        try:

            request = ChatRequest(
                repository_id=metadata.repository_id,
                question=item["question"],
                history=item.get("history", [])
            )

            response = chat_with_repository(request)

            expected = item["expected_symbols"]

            retrieval_hit = (
                any(
                    source.file_path == "bottle.py"
                    and source.symbol_name in expected
                    for source in response.sources
                )
                if expected
                else None
            )

            citation_text = re.sub(
                r"```[\s\S]*?```",
                "",
                response.answer
            )

            citation_text = re.sub(
                r"`[^`\n]*`",
                "",
                citation_text
            )

            citations = [
                a or b
                for a, b in re.findall(
                    r"(?<![\w\]])\[(\d+)\]|【(\d+)】",
                    citation_text
                )
            ]

            record = {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "history": item.get("history", []),
                "expected_symbols": expected,
                "expected_behavior": item["expected_behavior"],
                "answer": response.answer,
                "retrieval_hit": retrieval_hit,
                "citations": citations,
                "citation_present": bool(citations),
                "citation_ids_valid": validate_citations(
                    response.answer,
                    len(response.sources)
                ),
                "citation_validation_fallback": (
                    response.answer.startswith(
                        "I couldn't produce an answer "
                        "with valid source references"
                    )
                ),
                "execution_time": response.execution_time,
                "sources": [
                    source.model_dump()
                    for source in response.sources
                ],
                "manual_review": {
                    "correctness": None,
                    "groundedness": None,
                    "citation_support": None,
                    "expected_behavior_met": None,
                    "notes": ""
                },
                "error": None
            }

            print("Answer:", response.answer)
            print("Retrieval hit:", retrieval_hit)
            print("Citations:", citations)
            print("Latency:", response.execution_time)

        except Exception as exc:

            record = {
                "id": item["id"],
                "category": item["category"],
                "question": item["question"],
                "error": type(exc).__name__
            }

            print("Failed:", type(exc).__name__)

        records.append(record)

        # Preserve completed results if interrupted.
        output_path.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8"
        )

    successful = [
        r for r in records
        if r["error"] is None
    ]

    retrieval_cases = [
        r for r in successful
        if r["retrieval_hit"] is not None
    ]

    latencies = sorted(
        r["execution_time"]
        for r in successful
    )

    cited = [
        r for r in successful
        if r["citation_present"]
    ]

    report["metrics"] = {
        "total_cases": len(dataset),
        "completed_cases": len(successful),
        "failed_cases": len(dataset) - len(successful),
        "retrieval_hit_rate": (
            mean(r["retrieval_hit"] for r in retrieval_cases)
            if retrieval_cases else None
        ),
        "retrieval_cases": len(retrieval_cases),
        "citation_presence_rate": (
            mean(r["citation_present"] for r in successful)
            if successful else None
        ),
        "citation_id_validity": (
            mean(r["citation_ids_valid"] for r in cited)
            if cited else None
        ),
        "citation_validation_fallbacks": sum(
            r["citation_validation_fallback"]
            for r in successful
        ),
        "average_latency_seconds": (
            round(mean(latencies), 3)
            if latencies else None
        ),
        "p95_latency_seconds": (
            latencies[math.ceil(len(latencies) * 0.95) - 1]
            if latencies else None
        )
    }

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\n--- CHAT EVALUATION RESULTS ---")

    print(json.dumps(
        report["metrics"],
        indent=2
    ))

    print("\nResults saved to:", output_path)


if __name__ == "__main__":
    main()