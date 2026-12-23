"""The app folder ("home"): where every file of the app lives. Contract: ``knowledge/product/app-folder.md``.

Default ``<Documents>/<APP_NAME>``; the user may move it (Preferences, ``set-home``, the ``set_home`` tool). Layout::

    <home>/
      projects/<name>/<name><PROJECT_EXT>   one folder per project (assets/, exports/ inside)
      samples/                             examples copied from the app on first run (never overwritten)
      config/settings.json                 the app's settings (linked apps, preferences the server keeps)
      config/layouts/<name>.json           saved window layouts

The only file kept outside the app folder is the *pointer* to it, ``location.json`` in the system's per-user
configuration folder (``%APPDATA%/<APP_NAME>``, ``~/Library/Application Support/<APP_NAME>``,
``$XDG_CONFIG_HOME/<slug>``): it remembers a moved app folder. ``<SLUG>_HOME`` (or ``--home``) overrides everything for
one run; ``<SLUG>_CONFIG_DIR`` moves the pointer (tests).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import threading
from pathlib import Path

from . import APP_NAME, APP_SLUG

HOME_ENV = f"{APP_SLUG.upper()}_HOME"
CONFIG_ENV = f"{APP_SLUG.upper()}_CONFIG_DIR"
SUBDIRS = ("projects", "samples", "config", "config/layouts")
BUNDLED_SAMPLES = Path(__file__).resolve().parent.parent / "samples"  # frozen builds: see bundled_samples()


class HomeError(Exception):
    """The app folder cannot be used (bad path, no permission)."""


def is_abs(p: str) -> bool:
    return os.path.isabs(p) or p.startswith(("/", "\\")) or (len(p) > 1 and p[1] == ":")


def documents_dir() -> Path:
    """The user's Documents folder on this system (the home folder when there is none)."""
    home = Path.home()
    if sys.platform == "win32":
        try:  # the real location (it may be redirected, for example to OneDrive)
            import winreg

            key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as k:
                p = Path(os.path.expandvars(str(winreg.QueryValueEx(k, "Personal")[0])))
            if p.is_dir():
                return p
        except (OSError, ImportError):
            pass
    elif sys.platform != "darwin":
        cfg = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "user-dirs.dirs"
        try:
            for line in cfg.read_text(encoding="utf-8").splitlines():
                if line.startswith("XDG_DOCUMENTS_DIR="):
                    p = Path(line.split("=", 1)[1].strip().strip('"').replace("$HOME", str(home)))
                    if p.is_dir():
                        return p
        except OSError:
            pass
    d = home / "Documents"
    return d if d.is_dir() else home


def default_home() -> Path:
    return documents_dir() / APP_NAME


def config_dir() -> Path:
    """Where the pointer file lives: ``<SLUG>_CONFIG_DIR`` or the system's per-user configuration folder."""
    env = os.environ.get(CONFIG_ENV)
    if env:
        return Path(env)
    home = Path.home()
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming") / APP_NAME
    if sys.platform == "darwin":
        return home / "Library" / "Application Support" / APP_NAME
    return Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / APP_SLUG


def bundled_samples() -> Path:
    """The samples that ship with the app (``samples/`` beside the package, or inside a frozen build)."""
    frozen = getattr(sys, "_MEIPASS", None)
    return Path(frozen) / "samples" if frozen else BUNDLED_SAMPLES


def write_json(p: Path, data) -> None:
    """Atomic JSON write (a crash never leaves half a file)."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f"{p.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def read_json(p: Path, default=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


class Home:
    """The app folder of this run and its settings. ``fixed``: chosen for this run only (``--home``, env, tests)."""

    def __init__(self, fixed: str | os.PathLike | None = None, pointer_dir: str | os.PathLike | None = None):
        self.pointer_dir = Path(pointer_dir) if pointer_dir else config_dir()
        env = os.environ.get(HOME_ENV, "").strip()
        chosen = fixed or env or None
        self.fixed = chosen is not None
        self.source = "argument" if fixed else "env" if env else None
        if chosen:
            self.path = Path(chosen).expanduser().resolve()
        else:
            saved = (read_json(self.pointer_file, {}) or {}).get("home")
            if isinstance(saved, str) and saved and is_abs(saved):
                self.path, self.source = Path(saved), "saved"
            else:
                self.path, self.source = default_home(), "default"
        self.lock = threading.RLock()
        self._settings: dict | None = None

    # -- folders ------------------------------------------------------------------------------------------------------

    @property
    def pointer_file(self) -> Path:
        return self.pointer_dir / "location.json"

    @property
    def projects(self) -> Path:
        return self.path / "projects"

    @property
    def samples(self) -> Path:
        return self.path / "samples"

    @property
    def config(self) -> Path:
        return self.path / "config"

    @property
    def layouts(self) -> Path:
        return self.config / "layouts"

    @property
    def settings_file(self) -> Path:
        return self.config / "settings.json"

    def ensure(self) -> Path:
        """Create the folders and copy the bundled samples that are missing (never overwrites the user's)."""
        try:
            for sub in SUBDIRS:
                (self.path / sub).mkdir(parents=True, exist_ok=True)
        except OSError as e:
            raise HomeError(f"cannot create the app folder {self.path}: {e.strerror or e}") from e
        src = bundled_samples()
        if src.is_dir():
            for item in src.iterdir():
                dest = self.samples / item.name
                if dest.exists():
                    continue
                try:
                    if item.is_dir():
                        shutil.copytree(item, dest)
                    else:
                        shutil.copy2(item, dest)
                except OSError:
                    pass
        return self.path

    def move_to(self, path: str, *, copy: bool = False) -> Path:
        """Use another folder from now on (saved in the pointer). ``copy``: copy what the current folder holds and
        is missing there. Nothing is ever deleted."""
        if not isinstance(path, str) or not path.strip():
            raise HomeError("give the folder as a full path")
        path = path.strip()
        if not is_abs(path):
            raise HomeError("the app folder must be a full path")
        new = Path(path).expanduser().resolve()
        old = self.path
        with self.lock:
            self.path = new
            self.ensure()
            if copy and old != new and old.is_dir():
                for item in old.iterdir():
                    dest = new / item.name
                    if item.is_dir():
                        shutil.copytree(item, dest, dirs_exist_ok=True)
                    elif not dest.exists():
                        shutil.copy2(item, dest)
            self._settings = None
            self.fixed, self.source = False, "saved"
            if new == default_home():
                try:
                    self.pointer_file.unlink()
                except OSError:
                    pass
                self.source = "default"
            else:
                try:
                    write_json(self.pointer_file, {"home": new.as_posix()})
                except OSError as e:
                    raise HomeError(f"cannot write {self.pointer_file}: {e.strerror or e}") from e
        return new

    # -- settings -----------------------------------------------------------------------------------------------------

    @property
    def settings(self) -> dict:
        with self.lock:
            if self._settings is None:
                data = read_json(self.settings_file, {})
                self._settings = data if isinstance(data, dict) else {}
                if isinstance(self._settings.get("gpu"), bool):  # read by gpu.py here and in export processes
                    os.environ["YMIRLAND_GPU"] = "1" if self._settings["gpu"] else "0"
            return self._settings

    def save_settings(self) -> None:
        with self.lock:
            try:
                write_json(self.settings_file, self.settings)
            except OSError as e:
                raise HomeError(f"cannot write {self.settings_file}: {e.strerror or e}") from e

    def describe(self) -> dict:
        return {"home": self.path.as_posix(), "home_default": default_home().as_posix(),
                "home_exists": self.path.is_dir(), "home_fixed": self.fixed, "home_source": self.source,
                "projects": self.projects.as_posix(), "samples": self.samples.as_posix(),
                "config": self.config.as_posix(), "pointer_file": self.pointer_file.as_posix()}
