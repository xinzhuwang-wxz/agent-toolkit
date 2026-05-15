"""Test the MCP module."""


import pytest

from agent_toolkit.mcp.registry import ToolRegistry
from agent_toolkit.mcp.tools.example import ExampleGreetTool

# ---------------------------------------------------------------------------
# Existing tests — keep as-is
# ---------------------------------------------------------------------------


def test_example_tool_registered():
    """Example tool should be auto-registered."""
    tool_cls = ToolRegistry.get("example_greet")
    assert tool_cls is not None
    assert tool_cls.name == "example_greet"


def test_example_tool_schema():
    """Example tool should provide valid input schema."""
    schema = ExampleGreetTool.input_schema()
    assert schema["type"] == "object"
    assert "name" in schema["properties"]


@pytest.mark.asyncio
async def test_example_tool_execute():
    """Example tool should execute correctly."""
    instance = ExampleGreetTool()
    result = await instance.execute(name="test")
    assert result["success"] is True
    assert "test" in result["greeting"]


def test_list_tools_for_mcp():
    """List tools should return MCP-compatible format."""
    tools = ToolRegistry.list_tools_for_mcp()
    assert isinstance(tools, list)
    assert len(tools) >= 1
    for tool in tools:
        assert "name" in tool
        assert "description" in tool
        assert "inputSchema" in tool
