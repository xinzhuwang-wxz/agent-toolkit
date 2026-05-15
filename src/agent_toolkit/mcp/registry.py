"""MCP tool registry and base classes.

Inspired by Peekaboo's ToolRegistry + MCPAgentTool pattern:
    - Factory-based tool registration
    - JSON Schema input/output definitions
    - Structured error handling
    - Category-based tool grouping for AI consumption
"""

from __future__ import annotations

import abc
from enum import StrEnum
from typing import Any, ClassVar

from agent_toolkit.core.errors import ToolError, ToolErrorCode
from agent_toolkit.core.logging import get_logger

logger = get_logger("mcp.registry")


class ToolCategory(StrEnum):
    """Tool category — mirrors Peekaboo's CLI command categories."""

    CORE = "core"
    INTERACTION = "interaction"
    SYSTEM = "system"
    DATA = "data"
    NETWORK = "network"


class MCPTool(abc.ABC):
    """Base class for all MCP tools.

    Each tool defines:
        - name: Unique tool identifier (snake_case)
        - description: Human-readable description for AI agents
        - category: Which category this tool belongs to
        - input_schema: JSON Schema for tool arguments

    Inspired by Peekaboo's MCPTool protocol:
        - Each tool is a separate type
        - Tools define their own input schema
        - execute() receives parsed arguments and returns structured output
    """

    name: ClassVar[str]
    description: ClassVar[str]
    category: ClassVar[ToolCategory] = ToolCategory.CORE

    @classmethod
    @abc.abstractmethod
    def input_schema(cls) -> dict[str, Any]:
        """Return JSON Schema for this tool's arguments.

        Returns:
            A JSON Schema dict describing the expected parameters.
        """

    @abc.abstractmethod
    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        """Execute the tool with parsed arguments.

        Args:
            **kwargs: Arguments matching the input schema.

        Returns:
            A dict with at minimum {"success": bool, ...}.
        """


class ToolRegistry:
    """Static registry of all MCP tools.

    Replicates Peekaboo's ToolRegistry pattern:
        - Static tools dict
        - List tools for MCP server capability negotiation
        - Call tool by name with arguments
        - Category-based organization
    """

    _tools: ClassVar[dict[str, type[MCPTool]]] = {}

    @classmethod
    def register(cls, tool_cls: type[MCPTool]) -> None:
        """Register a tool class."""
        cls._tools[tool_cls.name] = tool_cls
        logger.debug("Registered MCP tool: %s", tool_cls.name)

    @classmethod
    def get(cls, name: str) -> type[MCPTool] | None:
        """Get a tool class by name."""
        return cls._tools.get(name)

    @classmethod
    def list_all(cls) -> dict[str, type[MCPTool]]:
        """List all registered tools."""
        return dict(cls._tools)

    @classmethod
    def list_by_category(cls, category: ToolCategory) -> list[type[MCPTool]]:
        """List tools in a specific category."""
        return [t for t in cls._tools.values() if t.category == category]

    @classmethod
    def list_tools_for_mcp(cls) -> list[dict[str, Any]]:
        """List tools in MCP format for server capability negotiation.

        Returns:
            List of tool definitions with name, description, and inputSchema.
        """
        tools = []
        for name, tool_cls in cls._tools.items():
            tools.append({
                "name": name,
                "description": tool_cls.description,
                "inputSchema": tool_cls.input_schema(),
            })
        return tools

    @classmethod
    async def call_tool(cls, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        """Call a tool by name with arguments.

        Args:
            name: Tool name.
            arguments: Tool arguments dict.

        Returns:
            Tool execution result.

        Raises:
            ToolError: If tool not found or execution fails.
        """
        tool_cls = cls.get(name)
        if tool_cls is None:
            raise ToolError(
                f"Tool not found: {name}",
                code=ToolErrorCode.MCP_TOOL_NOT_FOUND,
            )

        try:
            instance = tool_cls()
            return await instance.execute(**arguments)
        except ToolError:
            raise
        except Exception as e:
            logger.exception("Tool '%s' execution failed", name)
            raise ToolError(
                f"Tool '{name}' execution error: {e}",
                code=ToolErrorCode.MCP_TOOL_ERROR,
                detail={"tool": name, "args": arguments, "error": str(e)},
            ) from e


class AutoRegisteringTool(MCPTool):
    """Tool base that auto-registers on subclass definition."""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if hasattr(cls, "name") and cls.name:
            ToolRegistry.register(cls)
