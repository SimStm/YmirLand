"""Entry points of the two programs an app ships as:

    <app>       the editor: starts the local server, opens its own window, stops when the window is closed. A
                second start opens a window on the running editor instead of starting another server.
    <app>-cli   the command line (``ymirland/cli.py``).

From a source checkout the launchers ``ymirland.cmd`` / ``ymirland.sh`` and ``ymirland-cli.cmd`` / ``ymirland-cli.sh`` call these.
Design: ``knowledge/product/server.md``.
"""
from __future__ import annotations

import os
import sys

from . import APP_NAME, APP_SLUG, cli, interop, server
from .home import Home, config_dir


def _quiet_streams():
    """A windowed program has no console: ``sys.stdout`` / ``sys.stderr`` are None and a print would raise. Send
    them to a log file beside the app-folder pointer instead (overwritten at each start)."""
    if sys.stdout is not None and sys.stderr is not None:
        return None
    folder = config_dir()
    os.makedirs(folder, exist_ok=True)
    log = open(os.path.join(folder, f"{APP_SLUG}.log"), "w", encoding="utf-8", buffering=1)  # noqa: SIM115
    sys.stdout = sys.stdout or log
    sys.stderr = sys.stderr or log
    return log


def gui_main(argv: list[str] | None = None) -> int:
    """<app> [project file] [--home DIR] [--port N]: the app in its own window."""
    import argparse
    import os

    _quiet_streams()  # before argparse, which prints --help and errors
    parser = argparse.ArgumentParser(prog=APP_SLUG, description=f"{APP_NAME} window.")
    parser.add_argument("project", nargs="?", help="project file to open (what a double click on it passes)")
    parser.add_argument("--home", metavar="DIR", help="app folder for this session")
    parser.add_argument("--port", type=int, default=server.DEFAULT_PORT, help=f"port to try first (default {server.DEFAULT_PORT})")
    args = parser.parse_args(argv)
    project = os.path.abspath(args.project) if args.project else None
    url = server.running_instance(args.port)
    if url:
        server.open_editor(server.ask_to_open(url, project) if project else url, app=True)
        return 0
    home = Home(args.home)
    interop.register_self(home)
    try:
        server.serve(port=args.port, app=True, home=home, exit_when_closed=True, project=project)
    except OSError:  # the port is taken by something else: any free port will do
        server.serve(port=0, app=True, home=home, exit_when_closed=True, project=project)
    return 0


def cli_main(argv: list[str] | None = None) -> int:
    """<app>-cli ...: the command line under its program name."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) == 2 and args[0] == "--build-worker":  # the package process of a frozen build (build_worker.py)
        from . import build_worker

        build_worker.main(args[1])
        return 0
    return cli.main(argv, prog=f"{APP_SLUG}-cli")


if __name__ == "__main__":
    sys.exit(gui_main())
