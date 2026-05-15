"""Completions command.

Inspired by Peekaboo's `completions` command.
Generates shell completions for zsh, bash, and fish.
"""

from __future__ import annotations

import os
import sys

import click

from agent_toolkit.cli.registry import AutoRegisteringCommand, CommandCategory


class CompletionsCommand(AutoRegisteringCommand):
    """Generate shell completions."""

    name = "completions"
    category = CommandCategory.SYSTEM
    help = "Generate shell completions for zsh, bash, or fish"

    @classmethod
    def create_command(cls) -> click.Command:
        @click.command(name=cls.name, help=cls.help)
        @click.argument("shell", type=click.Choice(["zsh", "bash", "fish"]), required=False)
        @click.pass_context
        def cmd(ctx: click.Context, shell: str | None) -> None:
            """Generate shell completions for agent-toolkit."""
            if not shell:
                # Try to detect shell
                shell_env = os.environ.get("SHELL", "")
                if "zsh" in shell_env:
                    shell = "zsh"
                elif "bash" in shell_env:
                    shell = "bash"
                elif "fish" in shell_env:
                    shell = "fish"
                else:
                    click.echo(
                        "Could not detect shell. Please specify: zsh, bash, or fish.",
                        err=True
                    )
                    sys.exit(1)

            prog_name = ctx.find_root().info_name or "agent-toolkit"
            env_var = f"_{prog_name.upper().replace('-', '_')}_COMPLETE"

            # Use Click's internal completion generation
            os.environ[env_var] = f"{shell}_source"

            try:
                from click.shell_completion import get_completion_class
                comp_cls = get_completion_class(shell)
                if comp_cls:
                    comp = comp_cls(
                        ctx.find_root().command,
                        {},
                        prog_name,
                        env_var
                    )
                    click.echo(comp.source())
                else:
                    click.echo(f"Completion not supported for shell: {shell}", err=True)
                    sys.exit(1)
            except Exception as e:
                click.echo(f"Error generating completions: {e}", err=True)
                sys.exit(1)

        return cmd
