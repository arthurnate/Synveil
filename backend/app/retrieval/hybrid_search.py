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
        top_k: int | None = None
    ) -> list[SearchResult]:

        if not query.strip():
            return []

        if top_k is None:
            top_k = settings.retrieval_top_k

        if top_k <= 0:
            return []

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
                score=1 / (settings.rrf_k + rank),
                semantic_rank=rank
            )

        for rank, result in enumerate(
            keyword_results,
            start=1
        ):

            chunk_id = result.chunk.chunk_id

            contribution = (
                1 / (settings.rrf_k + rank)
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