import hashlib

import chromadb

from app.core.config import settings
from app.retrieval.embeddings import (
    embed_documents,
    embed_query
)
from app.schemas.repository import CodeChunk
from app.schemas.retrieval import SearchResult


class VectorStore:

    def __init__(self, repository_id: str):

        settings.chroma_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(settings.chroma_dir)
        )

        identifier = hashlib.sha256(
            repository_id.encode()
        ).hexdigest()[:24]

        self.collection_name = f"repo_{identifier}"

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )


    def index_chunks(
        self,
        chunks: list[CodeChunk]
    ) -> None:

        if not chunks:
            return

        batch_size = settings.embedding_batch_size

        for start in range(0, len(chunks), batch_size):

            batch = chunks[start:start + batch_size]

            documents = [
                chunk.content for chunk in batch
            ]

            embedding_texts = [
                (
                    f"File: {chunk.file_path}\n"
                    f"Symbol: {chunk.symbol_name or ''}\n"
                    f"Type: {chunk.chunk_type}\n"
                    f"{chunk.content}"
                )
                for chunk in batch
            ]

            embeddings = embed_documents(
                embedding_texts
            )

            metadatas = [
                {
                    "file_path": chunk.file_path,
                    "language": chunk.language,
                    "chunk_type": chunk.chunk_type,
                    "symbol_name": chunk.symbol_name or "",
                    "start_line": chunk.start_line,
                    "end_line": chunk.end_line
                }
                for chunk in batch
            ]

            self.collection.upsert(
                ids=[
                    chunk.chunk_id for chunk in batch
                ],
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas
            )

        print(
            f"Indexed {self.collection.count()} chunks."
        )

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[SearchResult]:

        count = self.collection.count()

        if count == 0 or top_k <= 0:
            return []

        result = self.collection.query(
            query_embeddings=[embed_query(query)],
            n_results=min(top_k, count),
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        results = []

        for rank, chunk_id in enumerate(
            result["ids"][0],
            start=1
        ):

            index = rank - 1

            metadata = result["metadatas"][0][index]

            chunk = CodeChunk(
                chunk_id=chunk_id,
                file_path=metadata["file_path"],
                language=metadata["language"],
                chunk_type=metadata["chunk_type"],
                symbol_name=(
                    metadata["symbol_name"] or None
                ),
                start_line=metadata["start_line"],
                end_line=metadata["end_line"],
                content=result["documents"][0][index]
            )

            distance = result["distances"][0][index]

            results.append(
                SearchResult(
                    chunk=chunk,
                    score=1 - distance,
                    semantic_rank=rank
                )
            )

        return results


    def count(self) -> int:
        return self.collection.count()


    def reset(self) -> None:

        self.client.delete_collection(
            name=self.collection_name
        )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
    

    