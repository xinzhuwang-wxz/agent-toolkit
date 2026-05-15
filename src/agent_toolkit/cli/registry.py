"""CLI command registry and base classes.

Inspired by Peekaboo's CommandRegistry: a static array of command entries,
each with a category. Categories group related commands for help output
and tool filtering.

Usage:
    # Define your command
    class MyCommand(CLICommand):
        name = "my-command"
        category = CommandCategory.CORE
        help = "Does something useful"

        def execute(self) -> None:
            ...

    # Register it
    CommandRegistry.register(MyCommand)
"""

from __future__ import annotations

import abc
from enum import StrEnum
from typing import ClassVar

import click


class CommandCategory(StrEnum):
    """Command category — mirrors Peekaboo's CommandRegistryEntry.Category."""

    CORE = "core"            # Core operations (config, status, version)
    INTERACTION = "interaction"  # User interactions
    SYSTEM = "system"        # System operations
    DATA = "data"            # Data processing
    MCP = "mcp"              # MCP server management


class CLICommand(abc.ABC):
    """Base class for all CLI commands.

    Subclasses define their own Click command/group with @cli.command().
    Registration is automatic via __init_subclass__.

    Attributes:
        name: Command name (CLI: `agent-toolkit <name>`).
        category: Which category this command belongs to.
        help: Short help text for --help output.
    """

    name: ClassVar[str]
    category: ClassVar[CommandCategory] = CommandCategory.CORE
    help: ClassVar[str] = ""

    @classmethod
    @abc.abstractmethod
    def create_command(cls) -> click.Command:
        """Create the Click Command object for this CLI command.

        Returns:
            A click.Command or click.Group instance.
        """
        ...


class CommandRegistry:
    """Static registry of all CLI commands.

    Replicates Peekaboo's CommandRegistry pattern:
        - Static entries array
        - Category-based grouping
        - Auto-discovery via __init_subclass__
    """

    _commands: ClassVar[dict[str, CLICommand]] = {}

    @classmethod
    def register(cls, command_cls: type[CLICommand]) -> None:
        """Register a command class."""
        instance = command_cls()
        cls._commands[command_cls.name] = instance

    @classmethod
    def get(cls, name: str) -> CLICommand | None:
        """Get a command by name."""
        return cls._commands.get(name)

    @classmethod
    def list_all(cls) -> dict[str, CLICommand]:
        """List all registered commands."""
        return dict(cls._commands)

    @classmethod
    def list_by_category(cls, category: CommandCategory) -> list[CLICommand]:
        """List commands in a specific category."""
        return [c for c in cls._commands.values() if c.category == category]

    @classmethod
    def categories(cls) -> dict[CommandCategory, list[CLICommand]]:
        """Group commands by category."""
        groups: dict[CommandCategory, list[CLICommand]] = {}
        for cmd in cls._commands.values():
            groups.setdefault(cmd.category, []).append(cmd)
        return groups


class AutoRegisteringCommand(CLICommand):
    """Command base that auto-registers on subclass definition."""

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if hasattr(cls, "name") and cls.name:
            CommandRegistry.register(cls)


def register_commands(cli: click.Group) -> None:
    """Register all discovered commands onto the Click group.

    Args:
        cli: The root Click group to add commands to.
    """
    for name, cmd_instance in CommandRegistry._commands.items():
        cmd = cmd_instance.create_command()
        cli.add_command(cmd, name=name)
