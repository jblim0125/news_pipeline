"""
시그널 처리 모듈
애플리케이션의 안전한 종료를 위한 시그널 핸들러를 제공합니다.
"""

import signal
import sys
from typing import Callable, List, Optional

from mobigen.logger.logger import get_logger


class SignalHandler:
    """
    애플리케이션 시그널 처리를 담당하는 클래스
    SIGINT (Ctrl+C), SIGTERM 등의 시그널을 처리하여 안전한 종료를 보장합니다.
    """

    def __init__(self):
        self.logger = get_logger(__name__)
        self.shutdown_callbacks: List[Callable[[], None]] = []
        self.is_shutting_down = False

        # 시그널 핸들러 등록
        self._register_signal_handlers()

    def _register_signal_handlers(self) -> None:
        """시그널 핸들러를 등록합니다."""
        # SIGINT (Ctrl+C) 처리
        signal.signal(signal.SIGINT, self._signal_handler)

        # SIGTERM 처리 (Docker, systemd 등에서 사용)
        signal.signal(signal.SIGTERM, self._signal_handler)

        self.logger.info("시그널 핸들러가 등록되었습니다 (SIGINT, SIGTERM)")

    def _signal_handler(self, signum: int, frame) -> None:
        """
        시그널을 받았을 때 호출되는 핸들러

        Args:
            signum: 시그널 번호
            frame: 현재 스택 프레임
        """
        signal_name = signal.Signals(signum).name
        self.logger.info(
            f"시그널 {signal_name} ({signum})을 받았습니다. 안전하게 종료를 시작합니다..."
        )

        if self.is_shutting_down:
            self.logger.warning("이미 종료 중입니다. 강제 종료합니다.")
            sys.exit(1)

        self.is_shutting_down = True
        self._execute_shutdown_callbacks()

        self.logger.info("애플리케이션이 안전하게 종료되었습니다.")
        sys.exit(0)

    def add_shutdown_callback(self, callback: Callable[[], None]) -> None:
        """
        종료 시 실행할 콜백 함수를 추가합니다.

        Args:
            callback: 종료 시 실행할 함수 (인자 없음)
        """
        self.shutdown_callbacks.append(callback)
        self.logger.debug(f"종료 콜백 함수가 추가되었습니다: {callback.__name__}")

    def _execute_shutdown_callbacks(self) -> None:
        """등록된 모든 종료 콜백 함수를 실행합니다."""
        for callback in self.shutdown_callbacks:
            try:
                self.logger.debug(f"종료 콜백 실행 중: {callback.__name__}")
                callback()
            except Exception as e:
                self.logger.error(f"종료 콜백 실행 중 오류 발생: {callback.__name__} - {e}")

    def is_graceful_shutdown(self) -> bool:
        """
        현재 안전한 종료 상태인지 확인합니다.

        Returns:
            bool: 안전한 종료 상태 여부
        """
        return self.is_shutting_down
