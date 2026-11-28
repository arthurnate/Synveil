import re

from rank_bm25 import BM25Okapi

from app.schemas.repository import CodeChunk
from app.schemas.retrieval import SearchResult


def tokenize(text: str) -> list[str]:

    # Preserve complete identifiers.
    original_tokens = re.findall(
        r"[A-Za-z0-9_]+",
        text
    )

    tokens = []

    for token in original_tokens:

        tokens.append(token.lower())

        # Split camelCase and PascalCase.
        expanded = re.sub(
            r"([A-Z]+)([A-Z][a-z])",
            r"\1 \2",
            token
        )

        expanded = re.sub(
            r"([a-z0-9])([A-Z])",
            r"\1 \2",
            expanded
        )

        # Split snake_case.
        expanded = expanded.replace("_", " ")

        parts = expanded.lower().split()

        tokens.extend(
            part for part in parts
            if part != token.lower()
        )

    return tokens


class KeywordSearch:

    def __init__(self, chunks: list[CodeChunk]):

        self.chunks = chunks

        corpus = [
            tokenize(
                f"{chunk.file_path} "
                f"{chunk.symbol_name or ''} "
                f"{chunk.content}"
            )
            for chunk in chunks
        ]

        self.index = (
            BM25Okapi(corpus)
            if corpus and any(corpus)
            else None
        )

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[SearchResult]:

        if self.index is None or top_k <= 0:
            return []

        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        scores = self.index.get_scores(
            query_tokens
        )

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )

        results = []

        for index in ranked_indices:

            if scores[index] <= 0:
                continue

            results.append(
                SearchResult(
                    chunk=self.chunks[index],
                    score=float(scores[index]),
                    keyword_rank=len(results) + 1
                )
            )

            if len(results) >= top_k:
                break

        return results