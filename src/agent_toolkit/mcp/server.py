"""MCP server — stdio transport, tool dispatch, crash recovery.

Inspired by Peekaboo's PeekabooMCPServer + peekaboo-mcp.js crash-restart wrapper:
    - stdio-based MCP protocol
    - JSON-RPC 2.0 message handling
    - Tool listing and calling via ToolRegistry
    - Graceful shutdown on SIGINT/SIGTERM
    - Crash-restart resilience in the wrapper script
"""

from __future__ import annotations

import asyncio
import json
import signal
import sys
from typing import Any

from agent_toolkit.core.config import load_config
from agent_toolkit.core.errors import ToolError
from agent_toolkit.core.logging import get_logger, setup_logging
from agent_toolkit.mcp.registry import ToolRegistry

logger = get_logger("mcp.server")


class MCPServer:
    """Minimal MCP server over stdio.

    Implements the Model Context Protocol for AI agent tool calling.
    Supports: initialize, tools/list, tools/call, notifications.

    Usage:
        server = MCPServer()
        await server.run()
    """

    def __init__(self) -> None:
        self._server_info = {
            "name": "agent-toolkit",
            "version": "0.1.0",
        }
        self._running = False

    async def run(self) -> None:
        """Run the MCP server on stdio.

        Messages are read line-by-line from stdin.
        Each line is a complete JSON-RPC 2.0 message.
        Responses are written to stdout.
        Logs go to stderr.
        """
        self._running = True
        logger.info("MCP server starting on stdio")

        # Set up signal handlers for graceful shutdown
        loop = asyncio.get_running_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, self._handle_shutdown)

        reader = asyncio.StreamReader()
        protocol = asyncio.StreamReaderProtocol(reader)
        await loop.connect_read_pipe(lambda: protocol, sys.stdin)

        while self._running:
            try:
                line = await reader.readline()
                if not line:
                    break

                line_str: str = line.decode("utf-8").strip()
                if not line_str:
                    continue

                request = json.loads(line_str)
                response = await self._handle_message(request)

                if response is not None:
                    sys.stdout.write(json.dumps(response) + "\n")
                    sys.stdout.flush()

            except json.JSONDecodeError as e:
                logger.error("Invalid JSON received: %s", e)
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Unhandled error in message loop")

        logger.info("MCP server stopped")

    def _handle_shutdown(self) -> None:
        """Graceful shutdown on signal."""
        logger.info("Received shutdown signal")
        self._running = False

    async def _handle_message(self, request: dict[str, Any]) -> dict[str, Any] | None:
        """Handle a single JSON-RPC 2.0 message.

        Returns:
            Response dict, or None for notifications.
        """
        method = request.get("method", "")
        msg_id = request.get("id")
        params = request.get("params", {})

        is_notification = msg_id is None

        try:
            match method:
                case "initialize":
                    result = self._handle_initialize(params)
                case "tools/list":
                    result = self._handle_tools_list()
                case "tools/call":
                    result = await self._handle_tools_call(params)
                case "notifications/initialized":
                    logger.info("Client initialized")
                    return None  # No response for notifications
                case "ping":
                    result = {}
                case _:
                    logger.warning("Unknown method: %s", method)
                    return self._error(msg_id, -32601, f"Method not found: {method}")

        except ToolError as e:
            return self._error(msg_id, -32000, str(e), data=e.to_dict())
        except Exception as e:
            logger.exception("Error handling method: %s", method)
            return self._error(msg_id, -32603, f"Internal error: {e}")

        if is_notification:
            return None

        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    def _handle_initialize(self, params: dict[str, Any]) -> dict[str, Any]:
        """Handle initialize request."""
        client_info = params.get("clientInfo", {})
        logger.info(
            "Client connected: %s v%s (protocol %s)",
            client_info.get("name", "unknown"),
            client_info.get("version", "?"),
            params.get("protocolVersion", "?"),
        )
        return {
            "protocolVersion": "2024-11-05",
            "serverInfo": self._server_info,
            "capabilities": {
                "tools": {},
            },
        }

    def _handle_tools_list(self) -> dict[str, Any]:
        """Handle tools/list request."""
        tools = ToolRegistry.list_tools_for_mcp()
        logger.debug("Listing %d tools", len(tools))
        return {"tools": tools}

    async def _handle_tools_call(self, params: dict[str, Any]) -> dict[str, Any]:
        """Handle tools/call request."""
        tool_name = params.get("name", "")
        arguments = params.get("arguments", {})

        logger.info("Tool call: %s(%s)", tool_name, json.dumps(arguments)[:200])
        result = await ToolRegistry.call_tool(tool_name, arguments)

        # MCP expects content array
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result, ensure_ascii=False, indent=2),
                }
            ]
        }

    def _error(
        self,
        msg_id: str | int | None,
        code: int,
        message: str,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Build a JSON-RPC 2.0 error response."""
        error = {"code": code, "message": message}
        if data:
            error["data"] = data
        return {"jsonrpc": "2.0", "id": msg_id, "error": error}


async def run_server() -> None:
    """Run the MCP server as an async entry point."""
    config = load_config()
    setup_logging(config)

    server = MCPServer()
    await server.run()


def main() -> None:
    """Synchronous entry point for the MCP server.

    Wraps the async server in asyncio.run().
    The shell wrapper (scripts/mcp-server.sh) provides crash-restart
    resilience, inspired by Peekaboo's peekaboo-mcp.js.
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
