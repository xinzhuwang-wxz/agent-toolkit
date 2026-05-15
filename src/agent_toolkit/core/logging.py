"""Logging configuration with JSON output support.

Inspired by Peekaboo's CLILogger: dual-mode (text + JSON),
structured output, and file handle-based streams.
"""

from __future__ import annotations

import json
import logging
import sys
from datetime import datetime, timezone

from agent_toolkit.core.config import Config


class _JSONFormatter(logging.Formatter):
    """JSON-structured log formatter for machine consumption."""

    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno,
        })


def setup_logging(config: Config) -> logging.Logger:
    """Configure logging based on config.

    Args:
        config: Application configuration.

    Returns:
        The root agent-toolkit logger.
    """
    logger = logging.getLogger("agent_toolkit")
    logger.setLevel(getattr(logging, config.log_level.upper(), logging.INFO))
    logger.handlers.clear()

    handler = logging.StreamHandler(sys.stderr)

    if config.log_format == "json":
        handler.setFormatter(_JSONFormatter())
    else:
        handler.setFormatter(logging.Formatter(
            fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        ))

    logger.addHandler(handler)
    return logger


def get_logger(name: str | None = None) -> logging.Logger:
    """Get a logger for a specific module.

    Args:
        name: Module name (e.g., 'cli', 'mcp.server'). Defaults to 'agent_toolkit'.

    Returns:
        Configured logger instance.
    """
    return logging.getLogger(f"agent_toolkit.{name}" if name else "agent_toolkit")
