"""Agent Toolkit — Universal CLI + MCP Server Framework.

A skeletal framework for building tools that can be called by AI agents
(Claude Code, Codex, OpenClaw, Hermes Agent, etc.) via both CLI and MCP.

Architecture (inspired by Peekaboo):
    core/        → Shared infrastructure (config, logging, errors)
    cli/         → CLI command registry + command base classes
    mcp/         → MCP server + tool registry + tool base classes
    templates/   → Copy-paste templates for new commands/tools
"""

__version__ = "0.1.0"
