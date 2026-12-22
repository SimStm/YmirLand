#!/usr/bin/env sh
# The app command line from a source checkout (macOS, Linux, Git Bash).
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="$ROOT/.venv/bin/python"
[ -x "$PY" ] || PY="$ROOT/.venv/Scripts/python.exe"
[ -x "$PY" ] || PY=python3
PYTHONPATH="$ROOT${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" -c "import sys; from ymirland.desktop import cli_main; sys.exit(cli_main())" "$@"
