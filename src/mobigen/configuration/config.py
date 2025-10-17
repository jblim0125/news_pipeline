"""
Configuration management for Smart News application.
Uses Pydantic v2 BaseSettings for configuration validation and loading.
"""

import os
from typing import Annotated, Any, Dict, Literal, Optional, Tuple, Type

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict, YamlConfigSettingsSource
from pydantic_settings.sources import PydanticBaseSettingsSource


class YamlAwareSettings(BaseSettings):
    """YAML 파일 인식 설정 베이스 클래스"""

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> Tuple[PydanticBaseSettingsSource, ...]:
        # init_settings에서 yaml_file_path를 찾아서 사용
        init_data = init_settings()
        yaml_path = init_data.get("yaml_file_path")

        # 클래스 이름을 기반으로 YAML 섹션 이름 결정
        yaml_section = cls.__name__.lower().replace("config", "")

        if yaml_path and os.path.exists(yaml_path) and yaml_section:
            yaml_source = YamlConfigSettingsSource(
                settings_cls=settings_cls, yaml_file=yaml_path, yaml_config_section=yaml_section
            )
            return (env_settings, yaml_source, init_settings)
        else:
            return (env_settings, init_settings)


class LoggingConfig(YamlAwareSettings):
    """Logging configuration settings."""

    model_config = SettingsConfigDict(env_prefix="LOGGING_")

    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level"
    )
    format: str = Field(
        default="%(asctime)s | %(levelname)s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
        description="Logging format",
    )
    console_output: bool = Field(default=True, description="Console output")
    file_output: bool = Field(default=False, description="File output")
    log_file: str = Field(
        default="/app/logs/news-data-pipeline.log",
        description="Log file path",
    )


class DatabaseConfig(YamlAwareSettings):
    """Database configuration settings."""

    model_config = SettingsConfigDict(env_prefix="DATABASE_")

    type: Annotated[Literal["postgresql"], Field(default="postgresql")]
    host: Annotated[Optional[str], Field(default="localhost")]
    port: Annotated[Optional[int], Field(ge=1, le=65535, default=5432)]
    database: Annotated[Optional[str], Field(default=None)]
    user: Annotated[Optional[str], Field(default=None)]
    password: Annotated[Optional[str], Field(default=None)]
    db_schema: Annotated[Optional[str], Field(default=None)]


class OpenAIConfig(YamlAwareSettings):
    """OpenAI configuration settings."""

    model_config = SettingsConfigDict(env_prefix="OPENAI_")

    api_key: Annotated[Optional[str], Field(default=None)]
    chat_model: Annotated[Optional[str], Field(default=None)]
    chunk_token: Annotated[Optional[int], Field(default=None)]
    embedding_model: Annotated[Optional[str], Field(default=None)]
    embedding_batch_size: Annotated[Optional[int], Field(default=None)]


class Config(BaseSettings):
    """Main configuration class that combines all configuration sections."""

    model_config = SettingsConfigDict(extra="ignore")

    yaml_file_path: Optional[str] = Field(default=None)

    logging: Optional[LoggingConfig] = Field(default_factory=LoggingConfig)
    database: Optional[DatabaseConfig] = Field(default_factory=DatabaseConfig)
    openai: Optional[OpenAIConfig] = Field(default_factory=OpenAIConfig)

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> Tuple[PydanticBaseSettingsSource, ...]:
        # init_settings에서 yaml_file_path를 찾아서 사용
        init_data = init_settings()
        yaml_path = init_data.get("yaml_file_path")

        if yaml_path and os.path.exists(yaml_path):
            yaml_source = YamlConfigSettingsSource(settings_cls=settings_cls, yaml_file=yaml_path)
            # 우선순위: ENV > YAML > INIT(kwargs) > DEFAULT
            return (env_settings, yaml_source, init_settings)
        else:
            return (env_settings, init_settings)
