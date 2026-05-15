"""Test the MCP module."""

import json

import pytest

from agent_toolkit.mcp.registry import ToolRegistry
from agent_toolkit.mcp.server import MCPServer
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


# ---------------------------------------------------------------------------
# Protocol-layer tests — call _handle_message directly (no stdio needed)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
async def test_server_initialize():
    """Send initialize request, verify response."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "clientInfo": {"name": "test-client", "version": "1.0"},
            "protocolVersion": "2024-11-05",
        },
    }
    response = await server._handle_message(request)
    assert response is not None
    assert response["jsonrpc"] == "2.0"
    assert response["id"] == 1
    assert "result" in response
    result = response["result"]
    assert result["protocolVersion"] == "2024-11-05"
    assert result["serverInfo"]["name"] == "agent-toolkit"
    assert result["serverInfo"]["version"] == "0.1.0"
    assert "tools" in result["capabilities"]


@pytest.mark.asyncio
async def test_server_tools_list():
    """Send tools/list, verify tools array."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/list",
    }
    response = await server._handle_message(request)
    assert response is not None
    assert "result" in response
    tools = response["result"]["tools"]
    assert isinstance(tools, list)
    assert len(tools) >= 1
    for tool in tools:
        assert "name" in tool
        assert "description" in tool
        assert "inputSchema" in tool


@pytest.mark.asyncio
async def test_server_tools_call():
    """Send tools/call for example_greet, verify result."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "example_greet",
            "arguments": {"name": "MCP-Test"},
        },
    }
    response = await server._handle_message(request)
    assert response is not None
    assert "result" in response
    result = response["result"]
    assert "content" in result
    assert len(result["content"]) == 1
    assert result["content"][0]["type"] == "text"
    content_data = json.loads(result["content"][0]["text"])
    assert content_data["success"] is True
    assert "MCP-Test" in content_data["greeting"]


@pytest.mark.asyncio
async def test_server_ping():
    """Send ping, verify empty result."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 4,
        "method": "ping",
    }
    response = await server._handle_message(request)
    assert response is not None
    assert response["result"] == {}


@pytest.mark.asyncio
async def test_server_unknown_method():
    """Send unknown method, verify error response."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "nonexistent/method",
    }
    response = await server._handle_message(request)
    assert response is not None
    assert "error" in response
    assert response["error"]["code"] == -32601
    assert "Method not found" in response["error"]["message"]


@pytest.mark.asyncio
async def test_server_tool_not_found():
    """Call nonexistent tool, verify error."""
    server = MCPServer()
    request = {
        "jsonrpc": "2.0",
        "id": 6,
        "method": "tools/call",
        "params": {
            "name": "nonexistent_tool",
            "arguments": {},
        },
    }
    response = await server._handle_message(request)
    assert response is not None
    assert "error" in response
    assert response["error"]["code"] == -32000
    assert "Tool not found" in response["error"]["message"]


@pytest.mark.asyncio
async def test_server_invalid_json():
    """Send malformed request dict — server must not crash (no raise)."""
    server = MCPServer()

    # Empty dict: no method, no id → error response (not a crash / raise)
    response = await server._handle_message({})
    assert response is not None
    assert "error" in response
    assert response["id"] is None  # no id in request → null id in response

    # Dict with random keys, no method, no id → error response, no crash
    response = await server._handle_message({"garbage": True})
    assert response is not None
    assert "error" in response

    # method=None → wildcard match → error response (has an id so not a notification)
    response = await server._handle_message({
        "jsonrpc": "2.0",
        "id": 7,
        "method": None,
    })
    assert response is not None
    assert "error" in response
    assert response["error"]["code"] == -32601
