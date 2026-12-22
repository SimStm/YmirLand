"""PyInstaller entry point of `ymirland` (the editor window): see ymirland/desktop.py."""
import sys

from ymirland.desktop import gui_main

sys.exit(gui_main())
