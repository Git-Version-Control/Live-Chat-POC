"""
Common logging configuration for the application.
Provides structured logging with proper configuration.
"""

import logging
import json
from typing import Dict, Any, Optional

from config.config import app_config


class JsonLikeFormatter(logging.Formatter):
    """Custom formatter to output logs in JSON-like format."""
    def format(self, record):
        log_record = {
            "asctime": self.formatTime(record, self.datefmt),
            "name": record.name,
            "levelname": record.levelname,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            log_record.update(record.extra)
        return json.dumps(log_record)


class StructuredLogger:
    """Structured logger with JSON-like formatting."""

    _loggers: Dict[str, logging.Logger] = {}

    @classmethod
    def get_logger(cls, name: str) -> 'StructuredLogger':
        """Get or create a logger instance."""
        if name not in cls._loggers:
            cls._loggers[name] = cls._setup_logger(name)

        return cls(cls._loggers[name])

    @classmethod
    def _setup_logger(cls, name: str) -> logging.Logger:
        """Setup structured logging."""
        logger = logging.getLogger(name)

        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = JsonLikeFormatter()
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(getattr(logging, app_config.LOG_LEVEL.upper(), logging.INFO))
            logger.propagate = False

        return logger

    def __init__(self, logger: logging.Logger):
        self.logger = logger

    def info(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log info message with structured data."""
        self.logger.info(message, extra={"extra": extra or {}})

    def error(self, message: str, extra: Optional[Dict[str, Any]] = None, exc_info: bool = False):
        """Log error message with structured data."""
        self.logger.error(message, extra={"extra": extra or {}}, exc_info=exc_info)

    def warning(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log warning message with structured data."""
        self.logger.warning(message, extra={"extra": extra or {}})

    def debug(self, message: str, extra: Optional[Dict[str, Any]] = None):
        """Log debug message with structured data."""
        self.logger.debug(message, extra={"extra": extra or {}})

    def log_operation(self, operation: str, success: bool, duration_ms: Optional[float] = None, **kwargs):
        """Log operation result with metadata."""
        level = "info" if success else "error"
        status = "success" if success else "failed"

        extra = {
            "operation": operation,
            "status": status,
            **kwargs
        }

        if duration_ms is not None:
            extra["duration_ms"] = duration_ms

        message = f"Operation {operation} {status}"
        getattr(self, level)(message, extra=extra)

    def log_redis_operation(self, operation: str, success: bool, **kwargs):
        """Log Redis-specific operation."""
        self.log_operation(f"redis_{operation}", success, **kwargs)


# Convenience function for getting logger
def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance."""
    return StructuredLogger.get_logger(name)