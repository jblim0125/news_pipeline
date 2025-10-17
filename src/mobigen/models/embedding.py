from typing import Annotated, List, Optional

from pydantic import BaseModel, Field


class EmbeddingRequest(BaseModel):
    data_id: Annotated[str, Field(description="데이터 ID")]
    data_content: Annotated[str, Field(description="데이터 내용")]


class EmbeddingResult(BaseModel):
    data_id: Annotated[Optional[str], Field(default=None, description="데이터 ID")]
    chunk_id: Annotated[Optional[int], Field(default=None, description="청크 ID")]
    chunk_content: Annotated[Optional[str], Field(default=None, description="청크 내용")]
    embedding: Annotated[Optional[List[float]], Field(default=None, description="임베딩 벡터")]
