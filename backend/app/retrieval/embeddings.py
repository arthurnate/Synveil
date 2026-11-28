from functools import lru_cache

from fastembed import TextEmbedding

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model() -> TextEmbedding:

    print("Loading embedding model...")

    return TextEmbedding(
        model_name=settings.embedding_model
    )


def embed_documents(
    documents: list[str]
) -> list[list[float]]:

    if not documents:
        return []

    model = get_embedding_model()

    embeddings = model.passage_embed(
        documents,
        batch_size=settings.embedding_batch_size
    )

    return [
        embedding.tolist()
        for embedding in embeddings
    ]


def embed_query(query: str) -> list[float]:

    model = get_embedding_model()

    embedding = next(
        model.query_embed(query)
    )

    return embedding.tolist()