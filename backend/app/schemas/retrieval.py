from pydantic import BaseModel

from app.schemas.repository import CodeChunk


class SearchResult(BaseModel):
    chunk: CodeChunk
    score: float

    semantic_rank: int | None = None
    keyword_rank: int | None = None