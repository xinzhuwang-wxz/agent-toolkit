# Agent Toolkit

**Universal CLI + MCP Server framework for building AI-agent-callable tools.**

A skeletal template that provides the complete CLI and MCP Server infrastructure — command registration, tool dispatch, configuration management, logging, crash recovery — without any domain-specific implementation. Clone, add your tools, and deploy.

Inspired by the architecture of [Peekaboo](https://github.com/openclaw/Peekaboo) (macOS automation via CLI + MCP).

## Architecture

```
agent-toolkit/
├── src/agent_toolkit/
│   ├── core/           # Configuration, logging, errors
│   │   ├── config.py       → Config singleton + YAML env-override
│   │   ├── logging.py      → Dual-mode (text+JSON) logging
│   │   └── errors.py       → ToolError with error codes
│   │
│   ├── cli/            # CLI command framework
│   │   ├── main.py         → Click entry point, JSON output mode
│   │   ├── registry.py     → CommandRegistry (inspired by Peekaboo)
│   │   └── commands/       → Auto-registering command classes
│   │       └── example.py  → Copy-paste template
│   │
│   ├── mcp/            # MCP server framework
│   │   ├── server.py       → stdio MCP server using official mcp SDK
│   │   ├── registry.py     → ToolRegistry + auto-registration
│   │   └── tools/          → Auto-registering tool classes
│   │       └── example.py  → Copy-paste template
│   │
│   └── templates/      # .template files for new commands/tools
│
├── scripts/
│   ├── cli.sh              # CLI wrapper
│   └── mcp-server.sh       # Crash-restart MCP wrapper (Peekaboo pattern)
│
└── tests/              # pytest test suite
```

## Quick Start

```bash
# Clone and set up
git clone https://github.com/YOUR_USER/agent-toolkit.git
cd agent-toolkit
python -m venv .venv && source .venv/bin/activate
pip install -e .

# Test the CLI
agent-toolkit --help
agent-toolkit version
agent-toolkit config

# Generate shell completions (like Peekaboo)
eval "$(agent-toolkit completions zsh)"  # or bash, fish

# Test the MCP server
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}' | agent-toolkit-mcp
```

## Adding Your Own Tools

### CLI Command

1. Copy `src/agent_toolkit/templates/cli_command.py.template` → `src/agent_toolkit/cli/commands/my_command.py`
2. Rename class, set `name`, `category`, `help`
3. Implement `create_command()` with Click
4. Register: add `from .my_command import MyCommand` to `commands/__init__.py`

### MCP Tool

1. Copy `src/agent_toolkit/templates/mcp_tool.py.template` → `src/agent_toolkit/mcp/tools/my_tool.py`
2. Rename class, set `name`, `description`, `category`
3. Define `input_schema()` (JSON Schema)
4. Implement `execute()` (async, returns dict)
5. Register: add `from .my_tool import MyTool` to `tools/__init__.py`

### Auto-Registration

Both CLI commands and MCP tools auto-register on import via `__init_subclass__`. Just import your module in the package `__init__.py` and they're available.

## Using with AI Agents

### Claude Code

```json
{
  "mcpServers": {
    "agent-toolkit": {
      "command": "/path/to/agent-toolkit/scripts/mcp-server.sh"
    }
  }
}
```

### Hermes Agent

```yaml
# config.yaml
mcp_servers:
  agent-toolkit:
    transport: stdio
    command: /path/to/agent-toolkit/scripts/mcp-server.sh
```

### Any MCP Client

The MCP server speaks the Model Context Protocol over stdio, utilizing the robust official Python `mcp` SDK. Connect any MCP-compatible client.

## Configuration

Create `~/.agent-toolkit/config.yaml`:

```yaml
log_level: INFO
log_format: text  # "text" or "json"

# Add your own config keys
my_api_key: "${MY_API_KEY_ENV}"
```

Override via environment: `AGENT_TOOLKIT_LOG_LEVEL=DEBUG agent-toolkit ...`

## Development

```bash
# Install dev deps
pip install -e ".[dev]"

# Lint
ruff check src/ tests/

# Type check
mypy src/

# Test
pytest tests/ -v
```

## Design Decisions

| Pattern | Source | Implementation |
|---------|--------|----------------|
| Command Registry | Peekaboo `CommandRegistry` | Static array + category enum |
| Auto-registration | Peekaboo `__init_subclass__` | Base class auto-registers subclasses |
| MCP Tool Registry | Peekaboo `ToolRegistry` | Factory-based, JSON Schema inputs |
| Crash-restart wrapper | Peekaboo `peekaboo-mcp.js` | Bash script with backoff |
| JSON output mode | Peekaboo `--json` flag | Click option + structured logging |
| Config singleton | Peekaboo `ConfigurationManager` | YAML + env override |
| Error codes | Peekaboo `ErrorCode` | Enum with structured detail dict |

## License

MIT
