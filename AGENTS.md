# Repository Guidelines

## Start Here
- This is a **template/framework** repo, not an application. There are no domain-specific tools.
- To add tools: copy from `src/agent_toolkit/templates/`, customize, register in `__init__.py`.
- Run `pytest tests/ -v` after any changes.

## Project Structure
- `src/agent_toolkit/core/` — Config, logging, errors. Stable, don't modify casually.
- `src/agent_toolkit/cli/` — CLI framework. Commands go in `commands/`.
- `src/agent_toolkit/mcp/` — MCP server framework. Tools go in `tools/`.
- `src/agent_toolkit/templates/` — Copy-paste `.template` files for new commands/tools.
- `scripts/` — Shell wrappers for CLI and MCP server (crash-restart).
- `tests/` — pytest tests with asyncio_mode=auto.

## Build & Test
```bash
pip install -e ".[dev]"
pytest tests/ -v
ruff check src/ tests/
mypy src/
```

## Coding Conventions
- Python 3.11+, type hints everywhere, strict mypy
- 100-char line limit (ruff)
- Click for CLI, async/await for MCP tools
- JSON Schema Draft 2020-12 for tool input schemas
- Auto-registration via `__init_subclass__` — no manual registry calls

## Adding Tools (The Only Thing You Should Do)
1. CLI: Copy `cli_command.py.template` → `commands/<name>.py`. Edit, register in `commands/__init__.py`.
2. MCP: Copy `mcp_tool.py.template` → `tools/<name>.py`. Edit, register in `tools/__init__.py`.
3. No other boilerplate needed. Auto-registration handles the rest.

## Commit Convention
- Conventional Commits: `feat(cli): add X command`, `feat(mcp): add Y tool`
