"""
SQLAlchemy 데이터베이스 세션 관리 모듈
"""

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from mobigen.configuration.config import DatabaseConfig
from mobigen.entity import Base
from mobigen.logger.logger import get_logger


class DatabaseSessionManager:
    """SQLAlchemy 데이터베이스 세션 관리 클래스"""

    def __init__(self, config: DatabaseConfig):
        """
        데이터베이스 세션 매니저 초기화

        Args:
            config: 데이터베이스 설정
        """
        self.logger = get_logger(__name__)
        self.config = config

        # 데이터베이스 URL 생성
        self.database_url = self._create_database_url()

        # 엔진 생성
        self.engine = create_engine(
            self.database_url,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            echo=False,  # SQL 쿼리 로깅 (개발시에만 True)
            connect_args={
                "options": (
                    f"-csearch_path={self.config.db_schema},public"
                    if self.config.db_schema
                    else None
                )
            },
        )

        # 세션 팩토리 생성
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)

        self.logger.info(
            f"SQLAlchemy 데이터베이스 세션 매니저 초기화 완료: {self.config.host}:{self.config.port}/{self.config.database}"
        )

    def _create_database_url(self) -> str:
        """데이터베이스 URL 생성"""
        return (
            f"postgresql://{self.config.user}:{self.config.password}"
            f"@{self.config.host}:{self.config.port}/{self.config.database}"
        )

    def get_session(self) -> Session:
        """새로운 데이터베이스 세션 생성"""
        return self.SessionLocal()

    @contextmanager
    def get_session_context(self) -> Generator[Session, None, None]:
        """
        컨텍스트 매니저를 사용한 세션 관리

        사용 예:
            with db_manager.get_session_context() as session:
                # 데이터베이스 작업
                pass
        """
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            self.logger.error(f"데이터베이스 세션 오류: {e}")
            raise
        finally:
            session.close()

    def test_connection(self) -> bool:
        """데이터베이스 연결 테스트"""
        try:
            with self.get_session_context() as session:
                session.execute("SELECT 1")
                return True
        except Exception as e:
            self.logger.error(f"데이터베이스 연결 테스트 실패: {e}")
            return False

    def create_tables(self) -> None:
        """데이터베이스 테이블 생성"""
        try:
            # 스키마가 설정된 경우 스키마 생성
            if self.config.db_schema:
                self._ensure_schema_exists()

            # 모든 테이블 생성 (외래 키 관계를 고려하여 순서대로)
            Base.metadata.create_all(bind=self.engine)
            self.logger.info("데이터베이스 테이블 생성 완료")
        except Exception as e:
            self.logger.error(f"테이블 생성 중 오류 발생: {e}")
            raise

    def _ensure_schema_exists(self) -> None:
        """스키마가 존재하는지 확인하고 없으면 생성"""
        try:
            with self.get_session_context() as session:
                # 스키마 존재 여부 확인
                result = session.execute(
                    text(
                        f"SELECT schema_name FROM information_schema.schemata WHERE schema_name = '{self.config.db_schema}'"
                    )
                ).fetchone()

                if not result:
                    # 스키마 생성
                    session.execute(text(f"CREATE SCHEMA IF NOT EXISTS {self.config.db_schema}"))
                    session.commit()
                    self.logger.info(f"스키마 '{self.config.db_schema}' 생성 완료")
                else:
                    self.logger.info(f"스키마 '{self.config.db_schema}' 이미 존재")
        except Exception as e:
            self.logger.error(f"스키마 생성 중 오류 발생: {e}")
            raise

    def drop_tables(self) -> None:
        """데이터베이스 테이블 삭제 (개발/테스트용)"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            self.logger.info("데이터베이스 테이블 삭제 완료")
        except Exception as e:
            self.logger.error(f"테이블 삭제 중 오류 발생: {e}")
            raise

    def close(self):
        """엔진 종료"""
        if self.engine:
            self.engine.dispose()
            self.logger.info("SQLAlchemy 엔진 종료 완료")
