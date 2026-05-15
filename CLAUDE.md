# CLAUDE.md — Agent Toolkit

## What This Is
A universal template for building CLI + MCP Server tools callable by AI agents.
No domain logic — just the framework skeleton.

## Key Patterns
- **Auto-registration**: Base classes (`AutoRegisteringCommand`, `AutoRegisteringTool`) use `__init_subclass__` to auto-register subclasses on import.
- **JSON output mode**: All CLI commands support `--json` flag for machine consumption.
- **Crash-restart**: `scripts/mcp-server.sh` restarts on crash with exponential backoff (max 5/60s).
- **Config singleton**: `Config` loads from YAML, overridden by env vars prefixed `AGENT_TOOLKIT_`.

## Critical Files
- `src/agent_toolkit/cli/registry.py` — CommandRegistry pattern
- `src/agent_toolkit/mcp/registry.py` — ToolRegistry + MCP protocol
- `src/agent_toolkit/mcp/server.py` — stdio JSON-RPC 2.0 MCP server
- `src/agent_toolkit/templates/` — Copy-paste starting points
