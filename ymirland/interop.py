"""Working with the other SIMSDEV Forge apps (AskrGarden, PBrokkR, ...). Contract: ``knowledge/product/interop.md``.

Apps never import each other's code: one app runs the other's **command line** as a child process and reads JSON.
An app can be used from either of the two forms it comes in:

- an **installed program** (the folder with ``<slug>.exe`` and ``<slug>-cli.exe``, a macOS ``.app``, or the CLI on the
  PATH): the CLI is run directly;
- a **source checkout** (the folder with the Python package and its ``.venv``): ``<venv python> -m <package>``.

Finding the apps, first hit per app wins:

1. **linked**: a folder or program the user chose (Preferences, ``link-app``), kept in ``config/settings.json``. A
   linked path that is wrong is reported, never silently replaced by another candidate;
2. **registry**: every Forge app that has run on this computer leaves ``<registry>/<slug>.json`` saying where it is
   (``%APPDATA%/SIMSDEV Forge/apps``, ``~/Library/Application Support/SIMSDEV Forge/apps``,
   ``$XDG_CONFIG_HOME/simsdev-forge/apps``; ``FORGE_APPS_DIR`` overrides it);
3. **path**: ``<slug>-cli`` on the PATH;
4. **installed**: the usual install folders (``%LOCALAPPDATA%/Programs/<Name>``, ``%ProgramFiles%/<Name>``,
   ``/Applications/<Name>.app``, ``~/.local/share/<slug>``, ``/opt/<slug>``);
5. **sibling**: when this app runs from source, checkouts beside it (``../<Name>``, ``../<slug>``, known aliases).

The *Forge app contract* every app made from the boilerplate offers (older apps may not yet):

    <cli> manifest                      -> {"format": "forge-app-manifest", "slug", "name", "version", "features": [...]}
    <cli> call <feature> --args JSON    -> the feature's JSON result on stdout (exit 0), or {"error"} (exit 1)

For an app without the contract, ``call_app`` can still pass plain CLI arguments (``argv``).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import APP_NAME, APP_SLUG, __version__
from .home import Home, read_json, write_json

REGISTRY_ENV = "FORGE_APPS_DIR"
MANIFEST_FORMAT = "forge-app-manifest"
REGISTRATION_FORMAT = "forge-app-registration"
VENV_PYTHONS = (".venv/Scripts/python.exe", ".venv/bin/python")
PROBE_TIMEOUT = 30.0
CALL_TIMEOUT = 600.0
OUTPUT_LIMIT = 200_000  # characters of a child's output kept in answers

# Forge apps known by name, so they are found before they ever ran on this computer. ``packages``: the Python package
# of a source checkout (its ``python -m`` name); ``aliases``: other folder names of a checkout.
KNOWN_APPS: dict[str, dict] = {
    "askrgarden": {"name": "AskrGarden", "packages": ["treegen"], "aliases": ["TreeGenerator"]},
    "pbrokkr": {"name": "PBrokkR", "packages": ["pbrgen"], "aliases": ["PBRGenerator", "pbr-generator"]},
}


class InteropError(Exception):
    def __init__(self, message: str, status: int = 400, log: str = ""):
        super().__init__(message)
        self.status = status
        self.log = log


@dataclass
class App:
    """One Forge app found on this computer."""

    slug: str
    name: str
    kind: str  # "installed" (a program) | "source" (a checkout)
    root: str  # the folder
    cli: list[str]  # the command that runs its CLI (argv prefix)
    gui: list[str] | None = None  # the command that opens its window, when known
    found_by: str = ""  # linked | registry | path | installed | sibling
    version: str | None = None
    contract: bool | None = None  # offers manifest / call (None: not probed yet)
    features: list[dict] = field(default_factory=list)
    problem: str | None = None

    def public(self) -> dict:
        d = asdict(self)
        d["features"] = [f.get("name") for f in self.features]
        return d


# ---- folders ---------------------------------------------------------------------------------------------------------


def registry_dir() -> Path:
    env = os.environ.get(REGISTRY_ENV, "").strip()
    if env:
        return Path(env)
    home = Path.home()
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / "SIMSDEV Forge" / "apps"
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / "SIMSDEV Forge" / "apps"
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "simsdev-forge" / "apps"


def frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def source_root() -> Path:
    return Path(__file__).resolve().parent.parent


def self_commands() -> tuple[str, list[str], list[str] | None, str]:
    """(kind, cli, gui, root) of this running app, as other apps should start it."""
    if frozen():
        folder = Path(sys.executable).resolve().parent
        ext = ".exe" if sys.platform == "win32" else ""
        cli = folder / f"{APP_SLUG}-cli{ext}"
        gui = folder / f"{APP_SLUG}{ext}"
        return ("installed", [str(cli)], [str(gui)] if gui.is_file() else None, folder.as_posix())
    root = source_root()
    py = next((root / v for v in VENV_PYTHONS if (root / v).is_file()), Path(sys.executable))
    pkg = Path(__file__).resolve().parent.name
    return ("source", [str(py), "-m", pkg], [str(py), "-m", f"{pkg}.desktop"], root.as_posix())


def register_self(home: Home | None = None) -> Path | None:
    """Leave ``<registry>/<slug>.json`` so the other Forge apps find this one. Never fails the caller."""
    kind, cli, gui, root = self_commands()
    entry = {"format": REGISTRATION_FORMAT, "version": 1, "slug": APP_SLUG, "name": APP_NAME, "app_version": __version__,
             "kind": kind, "root": root, "cli": cli, "gui": gui, "contract": True,
             "home": home.path.as_posix() if home else None}
    p = registry_dir() / f"{APP_SLUG}.json"
    try:
        old = read_json(p, {}) or {}
        if {k: v for k, v in old.items() if k != "updated"} == entry:
            return p
        from .project import now

        write_json(p, {**entry, "updated": now()})
        return p
    except OSError:
        return None


# ---- recognising an app from a folder or a program -------------------------------------------------------------------


def _exe_suffix() -> str:
    return ".exe" if sys.platform == "win32" else ""


def _is_program(p: Path) -> bool:
    if not p.is_file():
        return False
    return p.suffix.lower() == ".exe" if sys.platform == "win32" else os.access(p, os.X_OK)


def _name_for(slug: str) -> str:
    return KNOWN_APPS.get(slug, {}).get("name") or slug


def from_program_folder(folder: Path) -> App | None:
    """An installed program: ``<slug>-cli[.exe]`` in the folder (or in a macOS bundle's ``Contents/MacOS``)."""
    places = [folder]
    if folder.suffix == ".app":
        places.append(folder / "Contents" / "MacOS")
    places += [d / "Contents" / "MacOS" for d in folder.glob("*.app")] if folder.is_dir() else []
    for place in places:
        if not place.is_dir():
            continue
        for cli in sorted(place.glob(f"*-cli{_exe_suffix()}")):
            if not _is_program(cli):
                continue
            slug = cli.name[: -len(f"-cli{_exe_suffix()}")].lower()
            gui = place / f"{slug}{_exe_suffix()}"
            return App(slug, _name_for(slug), "installed", folder.as_posix(), [str(cli)],
                       [str(gui)] if _is_program(gui) else None)
    return None


def from_source_folder(folder: Path) -> App | None:
    """A source checkout: a Python package with ``__main__.py`` and the checkout's own ``.venv``."""
    if not folder.is_dir():
        return None
    pkgs = [d.name for d in sorted(folder.iterdir()) if d.is_dir() and (d / "__main__.py").is_file()
            and (d / "__init__.py").is_file()]
    if not pkgs:
        return None
    py = next((folder / v for v in VENV_PYTHONS if (folder / v).is_file()), None)
    slug = None
    for launcher in sorted(folder.glob("*-cli.cmd")) + sorted(folder.glob("*-cli.sh")):
        slug = launcher.name.rsplit("-cli.", 1)[0].lower()
        break
    pkg = pkgs[0]
    for s, info in KNOWN_APPS.items():
        hit = next((p for p in pkgs if p in info["packages"]), None)
        if hit:
            slug, pkg = s, hit
            break
    slug = slug or pkg
    if slug in pkgs:
        pkg = slug
    app = App(slug, _name_for(slug), "source", folder.as_posix(), [str(py), "-m", pkg] if py else [],
              [str(py), "-m", f"{pkg}.desktop"] if py and (folder / pkg / "desktop.py").is_file() else None)
    if py is None:
        app.problem = (f"{folder.as_posix()} has no .venv: create it as its README says "
                       "(python -m venv .venv, then pip install -r requirements.txt)")
    return app


def recognise(path: str | os.PathLike) -> App:
    """The Forge app at ``path``: a program folder, a source folder, a CLI program or a launcher file."""
    p = Path(path).expanduser()
    if p.is_file():
        if _is_program(p) and p.stem.lower().endswith("-cli"):
            slug = p.stem[:-4].lower()
            gui = p.with_name(f"{slug}{p.suffix}")
            return App(slug, _name_for(slug), "installed", p.parent.as_posix(), [str(p)],
                       [str(gui)] if _is_program(gui) else None)
        p = p.parent  # a launcher or the GUI program names its folder
    if not p.is_dir():
        raise InteropError(f"{p.as_posix()} is not a folder or a program", 404)
    app = from_program_folder(p) or from_source_folder(p)
    if app is None:
        raise InteropError(f"{p.as_posix()} holds no Forge app: expected the program folder (<app>.exe and "
                           "<app>-cli.exe) or the source folder (the Python package and its .venv)")
    return app


# ---- running another app ---------------------------------------------------------------------------------------------


def _run(cmd: list[str], timeout: float, cwd: str | None = None,
         app: App | None = None) -> subprocess.CompletedProcess:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    if app is not None and app.kind == "source":  # ``python -m <package>`` must find the checkout's package
        env["PYTHONPATH"] = os.pathsep.join([app.root, *filter(None, [env.get("PYTHONPATH")])])
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
                              cwd=cwd, env=env, stdin=subprocess.DEVNULL, creationflags=flags)
    except subprocess.TimeoutExpired as e:
        raise InteropError(f"{Path(cmd[0]).name} did not answer within {timeout:.0f} s", 504) from e
    except OSError as e:
        raise InteropError(f"cannot run {cmd[0]}: {e.strerror or e}", 500) from e


def probe(app: App) -> App:
    """Ask the app who it is: ``manifest`` (the contract), else ``--version``."""
    if not app.cli or app.problem:
        return app
    r = _run([*app.cli, "manifest"], PROBE_TIMEOUT, app=app)
    data = None
    if r.returncode == 0:
        try:
            data = json.loads(r.stdout)
        except ValueError:
            data = None
    if isinstance(data, dict) and data.get("format") == MANIFEST_FORMAT:
        app.contract = True
        app.slug = data.get("slug") or app.slug
        app.name = data.get("name") or app.name
        app.version = data.get("app_version")
        app.features = [f for f in data.get("features", []) if isinstance(f, dict)]
        return app
    app.contract = False
    r = _run([*app.cli, "--version"], PROBE_TIMEOUT, app=app)
    m = re.search(r"(\d+\.\d+\.\d+[\w.+-]*)", (r.stdout or "") + (r.stderr or ""))
    if r.returncode == 0 and m:
        app.version = m.group(1)
    elif r.returncode != 0:
        app.problem = f"{' '.join(app.cli)} --version failed: {(r.stderr or r.stdout).strip()[-400:]}"
    return app


def call(app: App, feature: str | None = None, arguments: dict | None = None, argv: list[str] | None = None,
         timeout: float = CALL_TIMEOUT, cwd: str | None = None) -> dict:
    """Run a feature of another app (the contract) or its CLI with plain arguments (``argv``)."""
    if app.problem:
        raise InteropError(app.problem, 409)
    if not app.cli:
        raise InteropError(f"{app.name} has no command line to run", 409)
    if argv is not None:
        r = _run([*app.cli, *argv], timeout, cwd, app)
        out = (r.stdout or "")[-OUTPUT_LIMIT:]
        try:
            parsed = json.loads(out) if out.strip() else None
        except ValueError:
            parsed = None
        return {"app": app.slug, "argv": argv, "exit_code": r.returncode, "stdout": out,
                "stderr": (r.stderr or "")[-OUTPUT_LIMIT:], "json": parsed}
    if not feature:
        raise InteropError("give a feature (and its arguments) or argv")
    if app.contract is None:
        probe(app)
    if not app.contract:
        raise InteropError(f"{app.name} {app.version or ''} does not offer the Forge app contract (manifest / call) "
                           "yet: update it, or pass plain CLI arguments in argv".replace("  ", " "), 409)
    r = _run([*app.cli, "call", feature, "--args", json.dumps(arguments or {}, ensure_ascii=False)], timeout,
             cwd, app)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        raise InteropError(f"{app.name} answered something that is not JSON (exit {r.returncode})", 502,
                           ((r.stderr or "") + (r.stdout or ""))[-4000:])
    if r.returncode != 0:
        msg = data.get("error") if isinstance(data, dict) else None
        raise InteropError(f"{app.name}: {msg or 'failed'}", int(data.get("status", 400)) if isinstance(data, dict)
                           else 400, (r.stderr or "")[-4000:])
    return data


# ---- discovery -------------------------------------------------------------------------------------------------------


def _install_candidates(slug: str, name: str) -> list[Path]:
    home = Path.home()
    if sys.platform == "win32":
        bases = [os.environ.get("LOCALAPPDATA", "") and Path(os.environ["LOCALAPPDATA"]) / "Programs",
                 os.environ.get("ProgramFiles") and Path(os.environ["ProgramFiles"]),
                 os.environ.get("ProgramFiles(x86)") and Path(os.environ["ProgramFiles(x86)"])]
        return [b / name for b in bases if b]
    if sys.platform == "darwin":
        return [Path("/Applications") / f"{name}.app", home / "Applications" / f"{name}.app"]
    return [home / ".local" / "share" / slug, Path("/opt") / slug, Path("/opt") / name]


def _sibling_candidates(slug: str, name: str) -> list[Path]:
    if frozen():
        return []
    parent = source_root().parent
    names = [name, slug, *KNOWN_APPS.get(slug, {}).get("aliases", [])]
    return [parent / n for n in dict.fromkeys(names)]


def linked(home: Home) -> dict[str, str]:
    data = home.settings.get("apps")
    return {k: v for k, v in data.items() if isinstance(v, str)} if isinstance(data, dict) else {}


def discover(home: Home, *, do_probe: bool = False, include_self: bool = False) -> list[App]:
    """Every Forge app found, one per slug (first source in the module docstring's order wins)."""
    found: dict[str, App] = {}

    def add(app: App | None, by: str) -> None:
        if app is None or (app.slug == APP_SLUG and not include_self) or app.slug in found:
            return
        app.found_by = by
        found[app.slug] = app

    for slug, path in linked(home).items():
        try:
            app = recognise(path)
            if app.slug != slug:
                app.problem = f"the linked folder holds {app.name}, not {_name_for(slug)}"
        except InteropError as e:
            app = App(slug, _name_for(slug), "unknown", path, [], problem=f"linked path: {e}")
        add(app, "linked")
    reg = registry_dir()
    if reg.is_dir():
        for f in sorted(reg.glob("*.json")):
            data = read_json(f, {}) or {}
            cli = data.get("cli")
            if data.get("format") != REGISTRATION_FORMAT or not isinstance(cli, list) or not cli:
                continue
            if not Path(cli[0]).is_file():  # moved or uninstalled since it last ran
                continue
            add(App(str(data.get("slug") or f.stem), str(data.get("name") or f.stem), str(data.get("kind") or ""),
                    str(data.get("root") or ""), [str(c) for c in cli], data.get("gui"),
                    version=data.get("app_version"), contract=bool(data.get("contract")) or None), "registry")
    for slug, info in KNOWN_APPS.items():
        if slug in found or slug == APP_SLUG:
            continue
        exe = shutil.which(f"{slug}-cli")
        if exe:
            try:
                add(recognise(exe), "path")
                continue
            except InteropError:
                pass
        for cand in _install_candidates(slug, info["name"]):
            app = from_program_folder(cand) if cand.exists() else None
            if app:
                add(app, "installed")
                break
        if slug in found:
            continue
        for cand in _sibling_candidates(slug, info["name"]):
            app = from_source_folder(cand) if cand.is_dir() else None
            if app and app.slug == slug:
                add(app, "sibling")
                break
    apps = sorted(found.values(), key=lambda a: a.name.lower())
    if do_probe:
        for app in apps:
            try:
                probe(app)
            except InteropError as e:
                app.problem = str(e)
    return apps


def find(home: Home, slug: str) -> App:
    slug = slug.strip().lower()
    for app in discover(home, include_self=slug == APP_SLUG):
        if app.slug == slug or app.name.lower() == slug:
            return app
    raise InteropError(f"{_name_for(slug)} was not found on this computer: install it, run it once, or link its "
                       "folder (link_app)", 404)


def manifest(features: list[dict]) -> dict:
    """This app's manifest (``<slug>-cli manifest``)."""
    kind, cli, gui, root = self_commands()
    return {"format": MANIFEST_FORMAT, "version": 1, "slug": APP_SLUG, "name": APP_NAME, "app_version": __version__,
            "kind": kind, "root": root, "features": features}
