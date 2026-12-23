# PyInstaller build of YmirLand: two programs in one folder (dist/ymirland/), sharing one copy of Python, numpy,
# Pillow and shapely.
#   ymirland      the editor: local server + its window, no console (ymirland/desktop.py gui_main)
#   ymirland-cli  the command line, `ymirland` under its release name (ymirland/desktop.py cli_main); it is also the
#                 process that builds one terrain package (`--build-worker`, ymirland/build_worker.py), because a
#                 frozen program has no `python -m`
# The built page (web/dist), the examples (samples/) and the engine packages (engine/) travel with the same layout as in
# the repository, so ymirland finds them the way it does from a checkout (server.WEB_DIST, bridges.ROOT, tiles.py)
# and home.bundled_samples() reads samples/ from the bundle.
# On macOS the same folder is also wrapped as dist/YmirLand.app. Installers (packaging/ymirland.iss for Windows, a
# .dmg of the .app for macOS) are made from this output by the release workflow.
# web/dist must be built first (cd web; npm ci; npm run build).
#
#   python -m PyInstaller --noconfirm --clean packaging/ymirland.spec
# Used by .github/workflows/release.yml; see knowledge/product/desktop-release.md.
import os
import sys

from PyInstaller.utils.hooks import collect_all, copy_metadata

ROOT = os.path.dirname(SPECPATH)  # noqa: F821 - defined by PyInstaller
if not os.path.isfile(os.path.join(ROOT, "web", "dist", "index.html")):
    raise SystemExit("web/dist is missing: build the page first (cd web; npm ci; npm run build)")

# Pillow stays (terrain images, exports); the tools used only in development do not travel.
EXCLUDES = ["bpy", "tkinter", "pytest", "_pytest", "pydoc_data", "lib2to3", "IPython", "matplotlib", "scipy"]
DATAS = [(os.path.join(ROOT, "LICENSE"), "."),
         (os.path.join(ROOT, "web", "dist"), os.path.join("web", "dist")),
         (os.path.join(ROOT, "samples"), "samples"),
         (os.path.join(ROOT, "engine"), "engine"),
         (os.path.join(ROOT, "ymirland", "ramps.json"), "ymirland"),
         (os.path.join(ROOT, "ymirland", "node_settings.json"), "ymirland")]
for notice in ("THIRD_PARTY_NOTICES.txt", "SOURCE.md"):  # shipped when the repository has them
    if os.path.isfile(os.path.join(ROOT, notice)):
        DATAS.append((os.path.join(ROOT, notice), "."))
BINARIES = []
HIDDEN = []
DATAS += copy_metadata("numpy")
for package in ("shapely", "wgpu"):  # the GEOS library; the wgpu-native library and its headers
    pkg_datas, pkg_binaries, pkg_hidden = collect_all(package)
    DATAS += pkg_datas
    BINARIES += pkg_binaries
    HIDDEN += pkg_hidden

with open(os.path.join(ROOT, "ymirland", "__init__.py"), encoding="utf-8") as f:
    VERSION = next(line.split('"')[1] for line in f if line.startswith("__version__"))
ICON = {"win32": os.path.join(SPECPATH, "ymirland.ico"),  # noqa: F821
        "darwin": os.path.join(SPECPATH, "ymirland.icns")}.get(sys.platform)  # noqa: F821


def analysis(script):
    return Analysis(  # noqa: F821
        [os.path.join(SPECPATH, script)], pathex=[ROOT], binaries=BINARIES, datas=DATAS, hiddenimports=HIDDEN,  # noqa: F821
        excludes=EXCLUDES, noarchive=False)


gui = analysis("ymirland_gui.py")
cli = analysis("ymirland_cli.py")
gui_exe = EXE(  # noqa: F821
    PYZ(gui.pure), gui.scripts, [], exclude_binaries=True, name="ymirland", console=False,  # noqa: F821
    icon=ICON, upx=False, contents_directory="_internal")
cli_exe = EXE(  # noqa: F821
    PYZ(cli.pure), cli.scripts, [], exclude_binaries=True, name="ymirland-cli", console=True,  # noqa: F821
    icon=ICON, upx=False, contents_directory="_internal")
folder = COLLECT(  # noqa: F821
    gui_exe, cli_exe, gui.binaries, gui.datas, cli.binaries, cli.datas, name="ymirland", upx=False)

if sys.platform == "darwin":
    # macOS also gets dist/YmirLand.app (the .dmg installer is made from it): the same folder as an app bundle.
    # LSUIElement keeps it out of the Dock: the program is a local server, and its window is the browser's.
    BUNDLE(  # noqa: F821
        folder, name="YmirLand.app", icon=ICON, bundle_identifier="br.dev.sims.ymirland", version=VERSION,
        info_plist={"CFBundleName": "YmirLand", "CFBundleDisplayName": "YmirLand",
                    "CFBundleShortVersionString": VERSION, "LSUIElement": True, "NSHighResolutionCapable": True})
