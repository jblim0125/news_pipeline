"""
Configuration 모듈에 대한 유닛테스트

이 테스트는 다음을 검증합니다:
1. 각 설정 클래스의 기본값 동작
2. 환경 변수에서 설정 로드
3. YAML 파일에서 설정 로드
4. 우선순위: default < file < env
5. 설정 병합 로직
"""

import os
import unittest

import pytest
import yaml
from pydantic import ValidationError
from pydantic_settings import SettingsConfigDict

from mobigen.configuration.config import (
    Config,
    DatabaseConfig,
    LoggingConfig,
    OpenAIConfig,
)


class TestLoggingConfig(unittest.TestCase):
    """LoggingConfig 클래스 테스트"""

    def test_default_values(self):
        """기본값 테스트"""
        config = LoggingConfig()

        self.assertEqual(config.level, "INFO")
        self.assertEqual(config.console_output, True)
        self.assertEqual(config.file_output, False)
        self.assertEqual(config.log_file, "/app/logs/news-data-pipeline.log")

    def test_env_variables(self):
        """환경 변수 테스트 (개별 클래스)"""
        # 기존 환경 변수 저장
        original_env = {}
        env_vars = {
            "LOGGING_LEVEL": "DEBUG",
            "LOGGING_CONSOLE_OUTPUT": "false",
            "LOGGING_FILE_OUTPUT": "true",
            "LOGGING_LOG_FILE": "test.log",
        }

        # 기존 환경 변수 저장
        for key in env_vars.keys():
            original_env[key] = os.environ.get(key)

        try:
            # 환경 변수 설정
            for key, value in env_vars.items():
                os.environ[key] = value

            config = LoggingConfig()

            self.assertEqual(config.level, "DEBUG")
            self.assertEqual(config.console_output, False)
            self.assertEqual(config.file_output, True)
            self.assertEqual(config.log_file, "test.log")
        finally:
            # 환경 변수 복원
            for key in env_vars.keys():
                if original_env[key] is not None:
                    os.environ[key] = original_env[key]
                elif key in os.environ:
                    del os.environ[key]


class TestDatabaseConfig(unittest.TestCase):
    """DatabaseConfig 클래스 테스트"""

    def test_default_values(self):
        """기본값 테스트"""
        config = DatabaseConfig()

        self.assertEqual(config.type, "postgresql")
        self.assertEqual(config.host, "localhost")
        self.assertEqual(config.port, 5432)
        self.assertIsNone(config.database)
        self.assertIsNone(config.user)
        self.assertIsNone(config.password)
        self.assertIsNone(config.db_schema)

    def test_env_variables(self):
        """환경 변수 테스트 (개별 클래스)"""
        # 기존 환경 변수 저장
        original_env = {}
        env_vars = {
            "DATABASE_TYPE": "postgresql",
            "DATABASE_HOST": "test-host",
            "DATABASE_PORT": "3306",
            "DATABASE_DATABASE": "test_db",
            "DATABASE_USER": "test_user",
            "DATABASE_PASSWORD": "test_pass",
            "DATABASE_DB_SCHEMA": "test_schema",
        }

        # 기존 환경 변수 저장
        for key in env_vars.keys():
            original_env[key] = os.environ.get(key)

        try:
            # 환경 변수 설정
            for key, value in env_vars.items():
                os.environ[key] = value

            config = DatabaseConfig()

            self.assertEqual(config.type, "postgresql")
            self.assertEqual(config.host, "test-host")
            self.assertEqual(config.port, 3306)
            self.assertEqual(config.database, "test_db")
            self.assertEqual(config.user, "test_user")
            self.assertEqual(config.password, "test_pass")
            self.assertEqual(config.db_schema, "test_schema")
        finally:
            # 환경 변수 복원
            for key in env_vars.keys():
                if original_env[key] is not None:
                    os.environ[key] = original_env[key]
                elif key in os.environ:
                    del os.environ[key]

    def test_port_validation(self):
        """포트 번호 유효성 검사 테스트"""
        # 유효한 포트 번호
        config = DatabaseConfig(port=8080)
        self.assertEqual(config.port, 8080)

        # 경계값 테스트
        config = DatabaseConfig(port=1)
        self.assertEqual(config.port, 1)

        config = DatabaseConfig(port=65535)
        self.assertEqual(config.port, 65535)


class TestOpenAIConfig(unittest.TestCase):
    """OpenAIConfig 클래스 테스트"""

    def test_default_values(self):
        """기본값 테스트"""
        config = OpenAIConfig()

        self.assertIsNone(config.api_key)
        self.assertIsNone(config.chat_model)
        self.assertIsNone(config.chunk_token)
        self.assertIsNone(config.embedding_model)
        self.assertIsNone(config.embedding_batch_size)

    def test_env_variables(self):
        """환경 변수 테스트 (개별 클래스)"""
        # 기존 환경 변수 저장
        original_env = {}
        env_vars = {
            "OPENAI_API_KEY": "test_api_key",
            "OPENAI_CHAT_MODEL": "gpt-4",
            "OPENAI_CHUNK_TOKEN": "500",
            "OPENAI_EMBEDDING_MODEL": "text-embedding-ada-002",
            "OPENAI_EMBEDDING_BATCH_SIZE": "100",
        }

        # 기존 환경 변수 저장
        for key in env_vars.keys():
            original_env[key] = os.environ.get(key)

        try:
            # 환경 변수 설정
            for key, value in env_vars.items():
                os.environ[key] = value

            config = OpenAIConfig()

            self.assertEqual(config.api_key, "test_api_key")
            self.assertEqual(config.chat_model, "gpt-4")
            self.assertEqual(config.chunk_token, 500)
            self.assertEqual(config.embedding_model, "text-embedding-ada-002")
            self.assertEqual(config.embedding_batch_size, 100)
        finally:
            # 환경 변수 복원
            for key in env_vars.keys():
                if original_env[key] is not None:
                    os.environ[key] = original_env[key]
                elif key in os.environ:
                    del os.environ[key]


class TestConfig(unittest.TestCase):
    """Config 메인 클래스 테스트"""

    def test_default_config(self):
        """기본 설정 테스트"""
        config = Config()

        # 각 섹션이 올바르게 초기화되었는지 확인
        self.assertIsInstance(config.logging, LoggingConfig)
        self.assertIsInstance(config.database, DatabaseConfig)
        self.assertIsInstance(config.openai, OpenAIConfig)

    def test_priority_default_env(self):
        """우선순위 테스트: default < env"""
        # 기존 환경 변수 저장
        original_env = {}
        env_vars = {
            "LOGGING_LEVEL": "DEBUG",  # 기본값 INFO를 덮어씀
            "DATABASE_HOST": "env-db-host",  # 기본값 localhost를 덮어씀
        }

        # 기존 환경 변수 저장
        for key in env_vars.keys():
            original_env[key] = os.environ.get(key)

        try:
            # 환경 변수 설정
            for key, value in env_vars.items():
                os.environ[key] = value

            config = Config()

            # 환경 변수가 최우선
            self.assertEqual(config.logging.level, "DEBUG")
            self.assertEqual(config.database.host, "env-db-host")

            # 기본값 (환경 변수에 없는 것)
            self.assertIsNone(config.database.database)  # 기본값
        finally:
            # 환경 변수 복원
            for key in env_vars.keys():
                if original_env[key] is not None:
                    os.environ[key] = original_env[key]
                elif key in os.environ:
                    del os.environ[key]

    def test_yaml_file_loading(self):
        """YAML 파일 로딩 테스트 - 기본 Config 생성"""
        # 기본 Config 생성 (YAML 파일 자동 로드)
        config = Config(yaml_file_path="config/config.dev.yml")

        # 각 섹션이 올바르게 초기화되었는지 확인
        self.assertIsInstance(config.logging, LoggingConfig)
        self.assertIsInstance(config.database, DatabaseConfig)
        self.assertIsInstance(config.openai, OpenAIConfig)

    def test_priority_env_over_file(self):
        """우선순위 테스트: env > file > default"""
        # 기존 환경 변수 저장
        original_env = {}
        env_vars = {
            "LOGGING_LEVEL": "ERROR",  # 파일의 DEBUG보다 env의 ERROR가 우선
            "DATABASE_HOST": "env-db-host",  # 파일의 192.168.109.254보다 env가 우선
            "DATABASE_PORT": "9999",  # 파일의 31032보다 env가 우선
            "OPENAI_CHAT_MODEL": "gpt-3.5-turbo",  # 파일의 gpt-4o-mini보다 env가 우선
        }

        # 기존 환경 변수 저장
        for key in env_vars.keys():
            original_env[key] = os.environ.get(key)

        try:
            # 환경 변수 설정
            for key, value in env_vars.items():
                os.environ[key] = value

            config = Config(yaml_file_path="config/config.dev.yml")

            # 디버깅: 실제 값들 확인
            print(f"Environment LOGGING_LEVEL: {os.environ.get('LOGGING_LEVEL')}")
            print(f"Config logging level: {config.logging.level}")
            print(f"Config logging: {config.logging}")

            # 환경 변수가 파일 설정을 덮어썼는지 확인
            self.assertEqual(config.logging.level, "ERROR")  # env > file (DEBUG)
            self.assertEqual(config.database.host, "env-db-host")  # env > file (192.168.109.254)
            self.assertEqual(config.database.port, 9999)  # env > file (31032)
            self.assertEqual(config.openai.chat_model, "gpt-3.5-turbo")  # env > file (gpt-4o-mini)

            # 파일에서 설정된 값들 (env에 없는 것)
            self.assertEqual(config.database.database, "auto_news_db")  # 파일에서
            self.assertEqual(config.database.user, "root")  # 파일에서
            self.assertEqual(config.database.password, "biris.manse")  # 파일에서
            self.assertEqual(config.openai.embedding_model, "text-embedding-3-small")  # 파일에서

            # 기본값 (파일과 env 모두에 없는 것)
            self.assertEqual(config.openai.api_key, "")  # 파일에서 빈 문자열로 설정됨

        finally:
            # 환경 변수 복원
            for key in env_vars.keys():
                if original_env[key] is not None:
                    os.environ[key] = original_env[key]
                elif key in os.environ:
                    del os.environ[key]

    def test_priority_file_over_default(self):
        """우선순위 테스트: file > default (env 없이)"""
        # 환경 변수 정리
        env_vars_to_clear = [
            "LOGGING_LEVEL",
            "DATABASE_HOST",
            "DATABASE_PORT",
            "OPENAI_CHAT_MODEL",
        ]

        original_env = {}
        for key in env_vars_to_clear:
            original_env[key] = os.environ.get(key)
            if key in os.environ:
                del os.environ[key]

        try:
            # YAML 파일만으로 Config 생성
            config = Config(yaml_file_path="config/config.dev.yml")

            # 파일 설정값 확인
            self.assertEqual(config.logging.level, "DEBUG")  # 파일에서
            self.assertEqual(config.database.host, "192.168.109.254")  # 파일에서
            self.assertEqual(config.database.port, 31032)  # 파일에서
            self.assertEqual(config.database.database, "auto_news_db")  # 파일에서
            self.assertEqual(config.openai.chat_model, "gpt-4o-mini")  # 파일에서

            # 기본값 확인 (파일에서 설정되지 않은 것)
            self.assertEqual(config.openai.api_key, "")  # 파일에서 빈 문자열로 설정됨

        finally:
            # 환경 변수 복원
            for key, value in original_env.items():
                if value is not None:
                    os.environ[key] = value

    def test_priority_default_only(self):
        """우선순위 테스트: default만 사용"""
        # 모든 관련 환경 변수 정리
        env_vars_to_clear = [
            "LOGGING_LEVEL",
            "DATABASE_HOST",
            "DATABASE_PORT",
            "OPENAI_CHAT_MODEL",
            "OPENAI_API_KEY",
        ]

        original_env = {}
        for key in env_vars_to_clear:
            original_env[key] = os.environ.get(key)
            if key in os.environ:
                del os.environ[key]

        try:
            # 기본 Config 생성 (YAML 파일 없이)
            config = Config()

            # 기본값 확인
            self.assertEqual(config.logging.level, "INFO")  # 기본값
            self.assertEqual(config.database.host, "localhost")  # 기본값
            self.assertEqual(config.database.port, 5432)  # 기본값
            self.assertIsNone(config.database.database)  # 기본값
            self.assertIsNone(config.openai.api_key)  # 기본값
            self.assertIsNone(config.openai.chat_model)  # 기본값

        finally:
            # 환경 변수 복원
            for key, value in original_env.items():
                if value is not None:
                    os.environ[key] = value
