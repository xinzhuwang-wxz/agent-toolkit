#!/usr/bin/env bash
# Agent Toolkit CLI wrapper
# Usage: ./scripts/cli.sh [command] [args...]
# 
# Ensures proper environment before running the Python CLI.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Activate virtual environment if it exists
if [ -f "$PROJECT_DIR/.venv/bin/activate" ]; then
    source "$PROJECT_DIR/.venv/bin/activate"
fi

# Run the CLI
exec python -m agent_toolkit.cli.main "$@"
