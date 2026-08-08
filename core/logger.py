"""
Math Simulations — Structured Logging
Uses structlog for machine-readable + human-readable output.
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

import structlog


def setup_logger(log_level: str | None = None, log_file: str | None = None) -> None:
    """
    Configure the logging stack. Call once at application start.

    Args:
        log_level: 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR'
        log_file: Optional path to write logs to file.
    """
    level = getattr(logging, (log_level or os.getenv("LOG_LEVEL", "INFO")).upper())

    handlers: list[logging.Handler] = [logging.StreamHandler(sys.stdout)]

    if log_file or os.getenv("LOG_FILE"):
        path = Path(log_file or os.getenv("LOG_FILE"))
        path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(path, encoding="utf-8"))

    logging.basicConfig(
        format="%(message)s",
        level=level,
        handlers=handlers,
    )

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.dev.ConsoleRenderer(colors=True),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str = "mathsim") -> structlog.BoundLogger:
    """Return a bound logger for a module."""
    return structlog.get_logger(name)
