"""Example CLI command — copy this as a template for new commands.

Usage:
    agent-toolkit example --name world
"""

from __future__ import annotations

import click

from agent_toolkit.cli.registry import AutoRegisteringCommand, CommandCategory


class ExampleCommand(AutoRegisteringCommand):
    """Example command demonstrating the pattern."""

    name = "example"
    category = CommandCategory.CORE
    help = "Example command (copy me to start!)"

    @classmethod
    def create_command(cls) -> click.Command:
        @click.command(name=cls.name, help=cls.help)
        @click.option("--name", default="world", help="Who to greet")
        @click.pass_context
        def cmd(ctx: click.Context, name: str) -> None:
            """Example command implementation."""
            config = ctx.obj.get("config")
            click.echo(f"Hello, {name}! (log_level={config.log_level})")

        return cmd
