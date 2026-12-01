from app.core.config import settings
from app.retrieval.vector_store import VectorStore
from app.retrieval.keyword_search import KeywordSearch
from app.schemas.repository import CodeChunk
from app.schemas.retrieval import SearchResult


class HybridRetriever:

    def __init__(
        self,
        repository_id: str,
        chunks: list[CodeChunk]
    ):

        self.vector_store = VectorStore(
            repository_id
        )

        self.keyword_search = KeywordSearch(
            chunks
        )

    def index(
        self,
        chunks: list[CodeChunk]
    ) -> None:

        self.vector_store.index_chunks(chunks)

    def search(
        self,
        query: str,
        top_k: int | None = None,
        semantic_weight: float | None = None,
        keyword_weight: float | None = None,
        strategy: str | None = None
    ) -> list[SearchResult]:

        if not query.strip():
            return []

        if top_k is None:
            top_k = settings.retrieval_top_k

        if top_k <= 0:
            return []

        strategy = (
            strategy
            if strategy is not None
            else settings.retrieval_strategy
        )

        if strategy == "semantic":
            return self.vector_store.search(
                query,
                top_k=top_k
            )

        if strategy == "keyword":
            return self.keyword_search.search(
                query,
                top_k=top_k
            )

        if strategy != "hybrid":
            raise ValueError(
                f"Unsupported retrieval strategy: {strategy}"
            )

        if semantic_weight is None:
            semantic_weight = settings.semantic_weight

        if keyword_weight is None:
            keyword_weight = settings.keyword_weight

        if (
            semantic_weight < 0
            or keyword_weight < 0
            or semantic_weight + keyword_weight <= 0
        ):
            raise ValueError("Invalid retrieval weights.")

        candidate_k = max(
            top_k,
            settings.retrieval_candidate_k
        )

        semantic_results = self.vector_store.search(
            query,
            top_k=candidate_k
        )

        keyword_results = self.keyword_search.search(
            query,
            top_k=candidate_k
        )

        combined: dict[str, SearchResult] = {}

        for rank, result in enumerate(
            semantic_results,
            start=1
        ):

            chunk_id = result.chunk.chunk_id

            combined[chunk_id] = SearchResult(
                chunk=result.chunk,
                score=semantic_weight / (settings.rrf_k + rank),
                semantic_rank=rank
            )

        for rank, result in enumerate(
            keyword_results,
            start=1
        ):

            chunk_id = result.chunk.chunk_id

            contribution = (
                keyword_weight / (settings.rrf_k + rank)
            )

            if chunk_id in combined:

                combined[chunk_id].score += contribution

                combined[chunk_id].keyword_rank = rank

            else:

                combined[chunk_id] = SearchResult(
                    chunk=result.chunk,
                    score=contribution,
                    keyword_rank=rank
                )

        ranked_results = sorted(
            combined.values(),
            key=lambda result: result.score,
            reverse=True
        )

        return ranked_results[:top_k]