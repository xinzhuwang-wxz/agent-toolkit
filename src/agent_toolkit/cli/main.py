"""CLI entry point and root command group.

Inspired by Peekaboo's PeekabooEntryPoint:
    - Configuration loading at startup
    - Commander (Click) dispatch
    - JSON output mode support
    - Structured error handling
"""

from __future__ import annotations

import json
import sys

import click

from agent_toolkit.cli.registry import register_commands
from agent_toolkit.core.config import load_config
from agent_toolkit.core.errors import ToolError
from agent_toolkit.core.logging import setup_logging


@click.group()
@click.option(
    "--json", "json_output", is_flag=True,
    help="JSON output mode for machine consumption",
)
@click.option(
    "--config", "config_path",
    type=click.Path(exists=True),
    help="Custom config file path",
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"]),
    default="INFO",
    help="Log level",
)
@click.version_option(version="0.1.0", prog_name="agent-toolkit")
@click.pass_context
def cli(ctx: click.Context, json_output: bool, config_path: str | None, log_level: str) -> None:
    """Agent Toolkit — CLI for AI-agent-callable tools.

    A universal framework for building tools that can be called by AI agents
    (Claude Code, Codex, OpenClaw, Hermes Agent) via CLI and MCP.
    """
    ctx.ensure_object(dict)

    config = load_config(path=config_path, log_level=log_level)
    setup_logging(config)

    ctx.obj["config"] = config
    ctx.obj["json_output"] = json_output


# ---------------------------------------------------------------------------
# Built-in commands
# ---------------------------------------------------------------------------

@cli.command("version")
@click.pass_context
def version_cmd(ctx: click.Context) -> None:
    """Show version and environment info."""
    import platform

    from agent_toolkit import __version__

    if ctx.obj.get("json_output"):
        click.echo(json.dumps({
            "name": "agent-toolkit",
            "version": __version__,
            "python": platform.python_version(),
            "platform": platform.platform(),
        }))
    else:
        click.echo(f"agent-toolkit v{__version__}")
        click.echo(f"Python: {platform.python_version()}")
        click.echo(f"Platform: {platform.platform()}")


@cli.command("config")
@click.option("--key", help="Show a specific config key")
@click.pass_context
def config_cmd(ctx: click.Context, key: str | None) -> None:
    """Show current configuration."""
    config = ctx.obj["config"]
    if ctx.obj.get("json_output"):
        data = {key: config.get(key)} if key else config._core.model_dump()
        click.echo(json.dumps(data, indent=2))
    else:
        if key:
            click.echo(f"{key} = {config.get(key)}")
        else:
            click.echo(f"Log level: {config.log_level}")
            click.echo(f"Log format: {config.log_format}")


# ---------------------------------------------------------------------------
# Auto-register commands from the registry
# ---------------------------------------------------------------------------

# Import commands to trigger auto-registration
import agent_toolkit.cli.commands  # noqa: E402, F401

register_commands(cli)


def main() -> None:
    """Main entry point for the CLI.

    Replicates Peekaboo's runPeekabooCLI():
        - Load configuration
        - Dispatch via Commander/Click
        - Structured error handling with exit codes
    """
    try:
        cli(standalone_mode=False)
        sys.exit(0)
    except ToolError as e:
        if any(a == "--json" for a in sys.argv):
            click.echo(json.dumps(e.to_dict()))
        else:
            click.echo(f"Error [{e.code.value}]: {e}", err=True)
        sys.exit(1)
    except click.exceptions.UsageError as e:
        if any(a == "--json" for a in sys.argv):
            click.echo(json.dumps({
                "error": True,
                "code": "USAGE_ERROR",
                "message": str(e),
            }))
        else:
            click.echo(f"Error: {e}", err=True)
        sys.exit(2)
    except Exception as e:
        if any(a == "--json" for a in sys.argv):
            click.echo(json.dumps({
                "error": True,
                "code": "FATAL",
                "message": str(e),
            }))
        else:
            click.echo(f"Fatal: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
