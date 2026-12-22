"""PyInstaller entry point of `ymirland-cli` (the command line): see ymirland/desktop.py."""
import sys

from ymirland.desktop import cli_main

sys.exit(cli_main())
