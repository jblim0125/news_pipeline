"""
뉴스 기사 청크 관련 리포지토리
하이브리드 검색을 위한 청크 데이터 CRUD 작업
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import insert

from mobigen.entity.news_article_chunk import NewsArticleChunk
from mobigen.logger.logger import get_logger
from mobigen.repository.db_session import DatabaseSessionManager


class NewsArticleChunkRepository:
    """뉴스 기사 청크 리포지토리"""

    def __init__(self, session_manager: DatabaseSessionManager):
        self.logger = get_logger(__name__)
        self.session_manager = session_manager

    def get_by_id(self, chunk_id: int) -> Optional[NewsArticleChunk]:
        """ID로 청크 조회"""
        with self.session_manager.get_session_context() as session:
            return (
                session.query(NewsArticleChunk)
                .filter(NewsArticleChunk.chunk_id == chunk_id)
                .first()
            )

    def get_by_article_id(self, article_id: UUID) -> List[NewsArticleChunk]:
        """기사 ID로 청크 목록 조회"""
        with self.session_manager.get_session_context() as session:
            return (
                session.query(NewsArticleChunk)
                .filter(NewsArticleChunk.article_id == article_id)
                .order_by(NewsArticleChunk.chunk_index)
                .all()
            )

    def create(self, chunk: NewsArticleChunk) -> NewsArticleChunk:
        """청크 생성"""
        with self.session_manager.get_session_context() as session:
            # search_tsv 컬럼을 제외하고 삽입 (Generated Column이므로 자동 생성됨)
            insert_stmt = (
                insert(NewsArticleChunk)
                .values(
                    article_id=chunk.article_id,
                    chunk_index=chunk.chunk_index,
                    title=chunk.title,
                    content=chunk.content,
                    source=chunk.source,
                    keywords=chunk.keywords,
                    embedding=chunk.embedding,
                    published_at=chunk.published_at,
                    # search_tsv는 제외 (Generated Column)
                )
                .returning(NewsArticleChunk)
            )

            result = session.execute(insert_stmt)
            session.commit()

            # 생성된 객체 반환 (세션에서 분리하여 detached 문제 방지)
            created_chunk = result.scalar_one()
            # 세션에서 객체를 분리하여 detached 상태로 만듦
            session.expunge(created_chunk)
            return created_chunk

    def update(self, chunk: NewsArticleChunk) -> NewsArticleChunk:
        """청크 업데이트"""
        with self.session_manager.get_session_context() as session:
            session.add(chunk)
            session.commit()
            session.refresh(chunk)
            return chunk

    def delete_by_id(self, chunk_id: int) -> None:
        with self.session_manager.get_session_context() as session:
            session.query(NewsArticleChunk).filter(NewsArticleChunk.chunk_id == chunk_id).delete()
