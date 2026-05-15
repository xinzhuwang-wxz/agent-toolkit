"""Example MCP tool — copy this as a template for new tools.

Usage (from MCP client / AI agent):
    {"name": "example_greet", "arguments": {"name": "world"}}
"""

from __future__ import annotations

from typing import Any, ClassVar

from agent_toolkit.mcp.registry import AutoRegisteringTool, ToolCategory


class ExampleGreetTool(AutoRegisteringTool):
    """Example MCP tool demonstrating the pattern."""

    name: ClassVar[str] = "example_greet"
    description: ClassVar[str] = (
        "Greet someone by name. Demonstrates the MCP tool pattern. "
        "Copy this file as a starting point for your own tools."
    )
    category: ClassVar[ToolCategory] = ToolCategory.CORE

    @classmethod
    def input_schema(cls) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The name to greet",
                    "default": "world",
                },
            },
            "required": [],
        }

    async def execute(self, **kwargs: Any) -> dict[str, Any]:
        name: str = kwargs.get("name", "world")
        return {
            "success": True,
            "greeting": f"Hello, {name}!",
            "tool": self.name,
        }
