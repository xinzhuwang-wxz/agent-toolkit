"""Test the CLI module."""

from click.testing import CliRunner

from agent_toolkit.cli.main import cli


def test_cli_help():
    """CLI help should work."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Agent Toolkit" in result.output


def test_cli_version():
    """Version command should work."""
    runner = CliRunner()
    result = runner.invoke(cli, ["version"])
    assert result.exit_code == 0
    assert "agent-toolkit" in result.output


def test_cli_version_json():
    """Version command with --json flag."""
    runner = CliRunner()
    result = runner.invoke(cli, ["--json", "version"])
    assert result.exit_code == 0
    assert '"name"' in result.output


def test_cli_config():
    """Config command should work."""
    runner = CliRunner()
    result = runner.invoke(cli, ["config"])
    assert result.exit_code == 0
    assert "Log level" in result.output
