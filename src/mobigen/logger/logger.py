"""
Logging configuration and setup for Smart News application.
Provides centralized logging functionality that can be used across the application.
"""

import inspect
import logging
import sys
from pathlib import Path
from typing import Optional

from mobigen.configuration.config import Config


class LoggerManager:
    """
    Centralized logging manager for the Smart News application.
    Handles logging configuration, setup, and provides utility methods for logging.
    """

    def __init__(self, config: Optional[Config] = None):
        """
        Initialize the LoggerManager.

        Args:
            config: Configuration instance. If None, logging will not be configured.
        """
        self.config = config
        self._is_configured = False

        if config is not None:
            self.setup_logging()

    def setup_logging(self, config: Optional[Config] = None) -> None:
        """
        Initialize logging configuration based on loaded config.

        Args:
            config: Configuration instance with logging settings.
                   If None, uses the config passed to constructor.
        """
        if config is not None:
            self.config = config

        if self.config is None:
            raise ValueError("Configuration is required to setup logging")

        log_config = self.config.logging

        # Configure root logger
        self.root_logger = logging.getLogger()
        self.root_logger.setLevel(getattr(logging, log_config.level))

        # Clear existing handlers
        for handler in self.root_logger.handlers[:]:
            self.root_logger.removeHandler(handler)

        # Create formatter
        formatter = logging.Formatter(log_config.format)

        # Add console handler if enabled
        if log_config.console_output:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(getattr(logging, log_config.level))
            console_handler.setFormatter(formatter)
            self.root_logger.addHandler(console_handler)

        # Add file handler if enabled
        if log_config.file_output:
            log_file_path = Path(log_config.log_file)
            log_file_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.FileHandler(log_file_path)
            file_handler.setLevel(getattr(logging, log_config.level))
            file_handler.setFormatter(formatter)
            self.root_logger.addHandler(file_handler)

        self._is_configured = True

        # Get logger for this module
        logger = logging.getLogger(__name__)
        logger.info("Logging system initialized successfully")

    def get_logger(self, name: Optional[str] = None) -> logging.Logger:
        """
        Get a logger instance with the specified name.

        Args:
            name: Logger name. If None, returns the logger for the calling module.

        Returns:
            Logger instance configured according to the application settings.
        """
        if name is None:
            # Get the name of the calling module
            frame = inspect.currentframe()
            try:
                # Go up one frame to get the caller's module
                caller_frame = frame.f_back
                name = caller_frame.f_globals.get("__name__", __name__)
            finally:
                # Always clean up the frame reference
                del frame

        return logging.getLogger(name)

    def log_config_summary(self) -> None:
        """
        Log a summary of the current configuration.

        """
        self.root_logger.info("Configuration summary:")
        self.root_logger.info(f"  - Log level: {self.config.logging.level}")
        self.root_logger.info(f"  - Console output: {self.config.logging.console_output}")
        self.root_logger.info(f"  - File output: {self.config.logging.file_output}")
        self.root_logger.info(f"  - Database host: {self.config.database.host}")

    def log_app_startup(self) -> None:
        """
        Log application startup information.
        """
        self.root_logger.info(f"Starting News Data Pipeline")


# Global logger manager instance
_logger_manager: Optional[LoggerManager] = None


def get_logger_manager(config: Optional[Config] = None) -> LoggerManager:
    """
    Get the global logger manager instance.

    Args:
        config: Configuration instance. If provided and no manager exists, creates a new one.

    Returns:
        LoggerManager instance.
    """
    global _logger_manager

    if _logger_manager is None and config is not None:
        _logger_manager = LoggerManager(config)
    elif _logger_manager is None:
        raise RuntimeError("LoggerManager not initialized. Call setup_logging() first.")

    return _logger_manager


def setup_logging(config: Config) -> LoggerManager:
    """
    Setup logging and return the logger manager.

    Args:
        config: Configuration instance.

    Returns:
        LoggerManager instance.
    """
    global _logger_manager
    _logger_manager = LoggerManager(config)
    return _logger_manager


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    Get a logger instance with the specified name.

    Args:
        name: Logger name. If None, returns the logger for the calling module.

    Returns:
        Logger instance configured according to the application settings.
        If LoggerManager is not initialized, returns a basic logger.
    """
    try:
        return get_logger_manager().get_logger(name)
    except RuntimeError:
        # LoggerManager가 초기화되지 않은 경우 기본 로거 반환
        if name is None:
            # 호출한 모듈의 이름을 가져오기
            frame = inspect.currentframe()
            try:
                # 한 단계 위 프레임으로 가서 호출자의 모듈 이름 가져오기
                caller_frame = frame.f_back
                name = caller_frame.f_globals.get("__name__", __name__)
            finally:
                # 프레임 참조 정리
                del frame

        # 기본 로거 설정 (콘솔 출력만)
        logger = logging.getLogger(name)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s [%(levelname)-8s] %(name)s:%(lineno)d - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)

        return logger
