"""
뉴스 기사 청크 관련 SQLAlchemy ORM 엔티티
문서의 news_article_chunks 테이블 구조에 맞춰 설계
"""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

if TYPE_CHECKING:
    from mobigen.models.keyword_extract import KeywordExtract

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSVECTOR, UUID
from sqlalchemy.orm import relationship

from . import Base


class NewsArticleChunk(Base):
    """뉴스 기사 청크 테이블 ORM 엔티티
    하이브리드 검색(BM25 + 벡터 + RRF)을 위한 청크 단위 데이터 저장
    """

    __tablename__ = "news_article_chunks"

    chunk_id = Column(BigInteger, primary_key=True, autoincrement=True)
    article_id = Column(
        UUID(as_uuid=True),
        ForeignKey("auto_news.original_data.id", ondelete="CASCADE"),
        nullable=False,
    )
    chunk_index = Column(Integer, nullable=False)
    title = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    source = Column(Text, nullable=False)
    keywords = Column(JSONB)
    embedding = Column(Vector(1536), nullable=False)  # vector(1536) 타입
    published_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now())
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now())
    keywords_text = Column(Text)
    mecab_tsv = Column(TSVECTOR)

    # 관계 설정
    article = relationship("OriginalData", back_populates="chunks")

    # 제약 조건
    __table_args__ = (
        UniqueConstraint("article_id", "chunk_index", name="uq_article_chunk_index"),
        # IVFFLAT 인덱스 (벡터 검색용)
        Index(
            "ix_news_article_chunks_embedding",
            "embedding",
            postgresql_using="ivfflat",
            postgresql_with={"lists": 100},
        ),
        Index(
            "ix_news_article_chunks_published_at",
            "published_at",
            postgresql_ops={"published_at": "DESC"},
        ),
        {"schema": "auto_news"},  # 스키마 설정
    )

    def __repr__(self):
        return f"<NewsArticleChunk(chunk_id={self.chunk_id}, article_id={self.article_id}, chunk_index={self.chunk_index})>"

    def set_keywords_from_extract(self, keyword_extract: "KeywordExtract") -> None:
        """KeywordExtract 객체로부터 키워드 설정"""
        from mobigen.models.keyword_extract import KeywordExtract

        self.keywords = keyword_extract.to_openai_format()

    def get_keyword_extract(self) -> "KeywordExtract":
        """저장된 키워드를 KeywordExtract 객체로 변환"""
        from mobigen.models.keyword_extract import KeywordExtract

        if self.keywords is None:
            return KeywordExtract()
        return KeywordExtract.from_openai_response(self.keywords)

    def to_dict(self) -> dict:
        """엔티티를 딕셔너리로 변환"""
        return {
            "chunk_id": self.chunk_id,
            "article_id": str(self.article_id) if self.article_id else None,
            "chunk_index": self.chunk_index,
            "title": self.title,
            "content": self.content,
            "source": self.source,
            "keywords": self.keywords,  # JSON 형태로 저장
            "embedding": self.embedding,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "NewsArticleChunk":
        """딕셔너리로부터 엔티티 생성"""
        # published_at 문자열을 datetime으로 변환
        published_at = None
        if data.get("published_at"):
            if isinstance(data["published_at"], str):
                published_at = datetime.fromisoformat(data["published_at"].replace("Z", "+00:00"))
            else:
                published_at = data["published_at"]

        return cls(
            chunk_id=data.get("chunk_id"),
            article_id=data.get("article_id"),
            chunk_index=data["chunk_index"],
            title=data["title"],
            content=data["content"],
            source=data["source"],
            keywords=data.get("keywords"),  # JSON 형태로 저장
            embedding=data["embedding"],
            published_at=published_at,
        )
