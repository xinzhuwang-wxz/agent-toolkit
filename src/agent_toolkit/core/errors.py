"""Error types for the toolkit.

Inspired by Peekaboo's ErrorCode enum and structured error handling.
All errors carry a machine-readable code for JSON output mode.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any


class ToolErrorCode(StrEnum):
    """Machine-readable error codes."""

    # Generic
    UNKNOWN = "UNKNOWN_ERROR"
    INVALID_ARGUMENT = "INVALID_ARGUMENT"
    NOT_FOUND = "NOT_FOUND"
    TIMEOUT = "TIMEOUT"

    # Configuration
    CONFIG_MISSING = "CONFIG_MISSING"
    CONFIG_INVALID = "CONFIG_INVALID"

    # MCP
    MCP_TOOL_NOT_FOUND = "MCP_TOOL_NOT_FOUND"
    MCP_TOOL_ERROR = "MCP_TOOL_ERROR"
    MCP_SERVER_ERROR = "MCP_SERVER_ERROR"

    # CLI
    CLI_COMMAND_NOT_FOUND = "CLI_COMMAND_NOT_FOUND"
    CLI_EXECUTION_ERROR = "CLI_EXECUTION_ERROR"


class ToolError(Exception):
    """Base error for all toolkit operations."""

    def __init__(
        self,
        message: str,
        code: ToolErrorCode = ToolErrorCode.UNKNOWN,
        detail: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.detail = detail or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "error": True,
            "code": self.code.value,
            "message": str(self),
            "detail": self.detail,
        }
