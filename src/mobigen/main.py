"""
Main entry point for Smart News application.
Handles configuration loading, logger initialization, and main application logic.
"""

import argparse
import os
import time
from pathlib import Path

from pydantic_settings import SettingsConfigDict

from mobigen.configuration.config import Config
from mobigen.logger.logger import get_logger, setup_logging
from mobigen.repository.db_session import DatabaseSessionManager
from mobigen.repository.news_article_repo import NewsArticleChunkRepository
from mobigen.repository.original_data_repo import OriginalDataRepository
from mobigen.services.openai_service import OpenAIService
from mobigen.services.pipeline import PipelineService
from mobigen.utils.signal_handler import SignalHandler


class Main:
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        self.config = self.load_configuration()
        self.logger_manager = setup_logging(self.config)
        self.logger = get_logger(__name__)

        self.signal_handler = SignalHandler()

    def load_configuration(self) -> Config:
        """
        Load application configuration

        Returns:
            Config instance with loaded settings.
        """
        try:
            # config_path가 상대 경로인 경우 절대 경로로 변환
            if self.config_path and not os.path.isabs(self.config_path):
                # Python 실행 위치를 기준으로 절대 경로 생성
                current_dir = Path.cwd()
                self.config_path = str(current_dir / self.config_path)

            # YAML 파일 경로가 제공된 경우 Config에 전달
            if self.config_path:
                config = Config(yaml_file_path=self.config_path)
            else:
                config = Config()
            return config
        except Exception as e:
            print(f"Error loading configuration: {e}")
            print("Using default configuration values")
            return Config()

    def run(self) -> None:
        """메인 실행 함수 - 각 모드별로 적절한 함수를 호출"""
        self.logger_manager.log_app_startup()
        self.logger_manager.log_config_summary()

        try:
            # 메인 애플리케이션 로직 실행
            self.pipeline_service.run()

        except KeyboardInterrupt:
            self.logger.info("사용자에 의해 애플리케이션이 중단되었습니다.")
        except Exception as e:
            self.logger.error(f"애플리케이션 실행 중 오류 발생: {e}")
            raise
        finally:
            self._cleanup_resources()

    def _cleanup_resources(self) -> None:
        """리소스 정리"""
        try:
            self.logger.info("리소스를 정리합니다...")
            if self.db_manager:
                self.db_manager.close()
        except Exception as e:
            self.logger.error(f"리소스 정리 중 오류 발생: {e}")

    def dependency_injection(self) -> None:
        """의존성 주입"""
        self.db_manager = DatabaseSessionManager(self.config.database)

        # 데이터베이스 테이블 생성
        # self.db_manager.create_tables()

        self.original_data_repository = OriginalDataRepository(self.db_manager)
        self.news_article_chunk_repository = NewsArticleChunkRepository(self.db_manager)

        self.openai_service = OpenAIService(self.config.openai)

        self.pipeline_service = PipelineService(
            self.original_data_repository, self.news_article_chunk_repository, self.openai_service
        )


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="News Data Pipeline Application",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 기본 실행 (오늘 날짜)
  python -m mobigen.main
  
  # 설정 파일 지정
  python -m mobigen.main -c config/config.yml
""",
    )

    parser.add_argument("-c", "--config", type=str, help="Path to configuration file (YAML format)")

    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    config_path = args.config if args.config else os.getenv("APP_CONFIG", None)
    main = Main(config_path=config_path)
    main.dependency_injection()
    main.run()
