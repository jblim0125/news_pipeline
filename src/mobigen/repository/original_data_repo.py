"""
뉴스 기사 원본 데이터 리포지토리 - SQLAlchemy ORM 기반
"""

from typing import List, Optional

from mobigen.configuration.config import DatabaseConfig
from mobigen.entity.original_data import OriginalData
from mobigen.logger.logger import get_logger
from mobigen.repository.db_session import DatabaseSessionManager


class OriginalDataRepository:
    """뉴스 기사 원본 데이터 리포지토리 클래스 - SQLAlchemy ORM 기반"""

    def __init__(self, session_manager: DatabaseSessionManager):
        """
        뉴스 기사 원본 데이터 리포지토리 초기화
        """
        self.logger = get_logger(__name__)
        self.session_manager = session_manager

    def get_by_id(self, id: str) -> Optional[OriginalData]:
        """ID로 원본 데이터 조회"""
        with self.session_manager.get_session_context() as session:
            return session.query(OriginalData).filter(OriginalData.id == id).first()

    def get_by_offset_and_limit(self, offset: int, limit: int) -> List[OriginalData]:
        """Offset와 Limit로 원본 데이터 조회"""
        with self.session_manager.get_session_context() as session:
            # 필요한 속성들을 미리 로드하여 detached 상태에서도 접근 가능하도록 함
            results = (
                session.query(OriginalData)
                .order_by(OriginalData.published_date.asc())
                .offset(offset)
                .limit(limit)
                .all()
            )
            # 객체들을 detached 상태로 만들어서 세션 외부에서도 사용 가능하도록 함
            for obj in results:
                session.expunge(obj)
            return results

    def create(self, original_data: OriginalData) -> OriginalData:
        """원본 데이터 생성"""
        with self.session_manager.get_session_context() as session:
            session.add(original_data)
            session.commit()
            session.refresh(original_data)
            return original_data

    def update(self, original_data: OriginalData) -> OriginalData:
        """원본 데이터 업데이트"""
        with self.session_manager.get_session_context() as session:
            session.add(original_data)
            session.commit()
            session.refresh(original_data)
            return original_data

    def delete_by_id(self, id: str) -> None:
        """원본 데이터 삭제"""
        with self.session_manager.get_session_context() as session:
            session.query(OriginalData).filter(OriginalData.id == id).delete()
