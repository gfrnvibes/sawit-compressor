"""
SawIt (Saw it) — Rotating File Logger & Console/GUI Callback Handler
"""
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Callable, List

from core.config import LOG_FILE


class CallbackLogHandler(logging.Handler):
    """Custom logging handler that forwards formatted log lines to GUI/CLI callbacks."""

    def __init__(self) -> None:
        super().__init__()
        self.callbacks: List[Callable[[str], None]] = []

    def add_callback(self, cb: Callable[[str], None]) -> None:
        if cb not in self.callbacks:
            self.callbacks.append(cb)

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record)
            for cb in list(self.callbacks):
                try:
                    cb(msg)
                except Exception:
                    pass
        except Exception:
            pass


_callback_handler = CallbackLogHandler()
_logger_initialized = False


def get_logger(name: str = "SawIt", log_path: Path = LOG_FILE) -> logging.Logger:
    global _logger_initialized
    logger = logging.getLogger("SawIt")
    if not _logger_initialized:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_path,
                maxBytes=5 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except Exception:
            pass

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        _callback_handler.setFormatter(formatter)
        logger.addHandler(_callback_handler)
        _logger_initialized = True

    return logger


def register_log_listener(callback: Callable[[str], None]) -> None:
    """Register a callback to receive live log lines in GUI."""
    get_logger()
    _callback_handler.add_callback(callback)
