"""MCP server — stdio transport, tool dispatch, crash recovery.

Uses the official Anthropic MCP Python SDK for robust JSON-RPC 2.0 handling.
Tool logic is handled by our ToolRegistry.
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
from typing import Any

import mcp.types as types
from mcp.server import NotificationOptions, Server
from mcp.server.models import InitializationOptions
from mcp.server.stdio import stdio_server

from agent_toolkit.core.config import load_config
from agent_toolkit.core.errors import ToolError
from agent_toolkit.core.logging import get_logger, setup_logging
from agent_toolkit.mcp.registry import ToolRegistry

logger = get_logger("mcp.server")

# Reduce spam from mcp internal logs
logging.getLogger("mcp").setLevel(logging.WARNING)


async def run_server() -> None:
    """Run the MCP server as an async entry point."""
    config = load_config()
    setup_logging(config)

    server = Server("agent-toolkit")

    @server.list_tools()  # type: ignore
    async def handle_list_tools() -> list[types.Tool]:
        logger.debug("Listing tools")
        mcp_tools = ToolRegistry.list_tools_for_mcp()

        return [
            types.Tool(
                name=t["name"],
                description=t["description"],
                inputSchema=t["inputSchema"],
            )
            for t in mcp_tools
        ]

    @server.call_tool()  # type: ignore
    async def handle_call_tool(
        name: str, arguments: dict[str, Any] | None
    ) -> list[types.TextContent | types.ImageContent | types.EmbeddedResource]:
        args = arguments or {}
        logger.info("Tool call: %s(%s)", name, json.dumps(args)[:200])

        try:
            result = await ToolRegistry.call_tool(name, args)
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps(result, ensure_ascii=False, indent=2),
                )
            ]
        except ToolError as e:
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps({
                        "error": True,
                        "code": e.code.value,
                        "message": str(e),
                        "data": e.to_dict()
                    }, ensure_ascii=False, indent=2)
                )
            ]
        except Exception as e:
            logger.exception("Error executing tool")
            return [
                types.TextContent(
                    type="text",
                    text=json.dumps({
                        "error": True,
                        "message": f"Internal error: {e}"
                    }, ensure_ascii=False, indent=2)
                )
            ]

    logger.info("MCP server starting on stdio")

    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(
                read_stream,
                write_stream,
                InitializationOptions(
                    server_name="agent-toolkit",
                    server_version="0.1.0",
                    capabilities=server.get_capabilities(
                        notification_options=NotificationOptions(),
                        experimental_capabilities={},
                    ),
                ),
            )
    except asyncio.CancelledError:
        logger.info("MCP server stopped")
    except Exception:
        logger.exception("Fatal error in MCP server")


def main() -> None:
    """Synchronous entry point for the MCP server.

    Wraps the async server in asyncio.run().
    The shell wrapper (scripts/mcp-server.sh) provides crash-restart
    resilience.
    """
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        logger.info("MCP server interrupted")
    except Exception:
        logger.exception("MCP server crashed")
        sys.exit(1)


if __name__ == "__main__":
    main()
