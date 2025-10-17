"""
뉴스 기사 원본 데이터 테이블 ORM 엔티티
"""

from datetime import datetime
from typing import Dict, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column, DateTime, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID
from sqlalchemy.orm import relationship

from . import Base


class OriginalData(Base):
    """원본 데이터 테이블 ORM 엔티티"""

    __tablename__ = "original_data"

    # UUID를 PostgreSQL UUID 타입으로 정의하고 기본값으로 gen_random_uuid() 사용
    id = Column(
        PostgresUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=func.gen_random_uuid(),
    )
    title = Column(Text, nullable=False)
    url = Column(Text, nullable=False)
    publisher = Column(Text, nullable=False)
    published_date = Column(DateTime(timezone=True))
    reporter = Column(Text)
    contents = Column(Text)
    summary = Column(Text)
    # JSONB 타입으로 정의하여 PostgreSQL의 JSON 기능 활용
    images = Column(JSONB)
    source = Column(Text)

    # 관계 설정
    chunks = relationship(
        "NewsArticleChunk", back_populates="article", cascade="all, delete-orphan"
    )

    # 제약 조건: title과 publisher의 조합이 유니크해야 함
    __table_args__ = (
        UniqueConstraint("title", "publisher", name="original_data_unique"),
        {"schema": "auto_news"},  # 스키마 설정
    )

    def __repr__(self):
        return f"<OriginalData(id={self.id}, title='{self.title[:50]}...', publisher='{self.publisher}')>"

    def to_dict(self) -> Dict:
        """엔티티를 딕셔너리로 변환"""
        return {
            "id": str(self.id) if self.id else None,
            "title": self.title,
            "url": self.url,
            "publisher": self.publisher,
            "published_date": self.published_date.isoformat() if self.published_date else None,
            "reporter": self.reporter,
            "contents": self.contents,
            "summary": self.summary,
            "images": self.images,
            "source": self.source,
        }

    @classmethod
    def from_dict(cls, data: Dict) -> "OriginalData":
        """딕셔너리로부터 엔티티 생성"""
        # published_date 문자열을 datetime으로 변환
        published_date = None
        if data.get("published_date"):
            if isinstance(data["published_date"], str):
                published_date = datetime.fromisoformat(
                    data["published_date"].replace("Z", "+00:00")
                )
            else:
                published_date = data["published_date"]

        return cls(
            id=UUID(data["id"]) if data.get("id") else None,
            title=data["title"],
            url=data["url"],
            publisher=data["publisher"],
            published_date=published_date,
            reporter=data.get("reporter"),
            contents=data.get("contents"),
            summary=data.get("summary"),
            images=data.get("images"),
            source=data.get("source"),
        )
