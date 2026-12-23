"""The project: one folder with the app's JSON document and the files that complement it. Contract:
``knowledge/product/file-format.md``.

    <home>/projects/<name>/
      <name><PROJECT_EXT>     the document (JSON, UTF-8, 2-space indent)
      assets/                 files the document uses (copied in by ``import_asset``), referenced by relative path
      exports/                what the app writes out (``export_project``)
      thumbnail.jpg, thumbnail-map.jpg   its pictures, 3D and from above; the document carries them too (``preview``)

The document is the only source of truth; paths inside it are relative to the project folder, so a project can be
moved, zipped or sent as a whole. A real app replaces the demo ``items`` with its own data and keeps the envelope
(``format``, ``version``, ``app``, ``name``, ``created``, ``modified``) and the migration chain.
"""
from __future__ import annotations

import base64
import copy
import re
import shutil
import threading
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from . import APP_NAME, PROJECT_EXT, PROJECT_FORMAT, __version__
from .home import read_json, write_json

VERSION = 1
KINDS = ("note", "task", "asset")
COLORS = ("slate", "green", "blue", "amber", "violet", "red")
ASSETS, EXPORTS = "assets", "exports"
PICTURES = {"view": "thumbnail.jpg", "map": "thumbnail-map.jpg"}
_writing = threading.RLock()
_BAD_NAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}


class ProjectError(Exception):
    """A project cannot be read, written or changed as asked. ``status`` maps to HTTP (400 bad input, 404 missing,
    409 conflict)."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def safe_name(raw, limit: int = 60) -> str:
    """A user-given name as a safe file / folder name: no path or reserved characters, no reserved Windows names."""
    if not isinstance(raw, str):
        raise ProjectError("missing name")
    name = _BAD_NAME_CHARS.sub("", raw).strip().strip(".")[:limit].rstrip(". ")
    if not name or name.split(".")[0].lower() in _RESERVED:
        raise ProjectError(f"bad name: {raw!r}")
    return name


# ---- the document ----------------------------------------------------------------------------------------------------


def new_document(name: str) -> dict:
    t = now()
    return {"format": PROJECT_FORMAT, "version": VERSION, "app": {"name": APP_NAME, "version": __version__},
            "name": name, "created": t, "modified": t, "items": []}


def item_problems(item, where: str = "item") -> list[str]:
    if not isinstance(item, dict):
        return [f"{where}: must be an object"]
    out = []
    if not isinstance(item.get("id"), str) or not item["id"]:
        out.append(f"{where}.id: required")
    name = item.get("name")
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 80:
        out.append(f"{where}.name: 1 to 80 characters")
    if item.get("kind") not in KINDS:
        out.append(f"{where}.kind: one of {', '.join(KINDS)}")
    if item.get("color") not in COLORS:
        out.append(f"{where}.color: one of {', '.join(COLORS)}")
    size = item.get("size")
    if isinstance(size, bool) or not isinstance(size, (int, float)) or not 0 <= size <= 100:
        out.append(f"{where}.size: a number from 0 to 100")
    if not isinstance(item.get("enabled"), bool):
        out.append(f"{where}.enabled: true or false")
    notes = item.get("notes")
    if not isinstance(notes, str) or len(notes) > 2000:
        out.append(f"{where}.notes: text up to 2000 characters")
    f = item.get("file")
    if f is not None and (not isinstance(f, str) or not f or f.startswith(("/", "\\")) or ".." in Path(f).parts
                          or (len(f) > 1 and f[1] == ":")):
        out.append(f"{where}.file: a path relative to the project folder")
    known = {"id", "name", "kind", "color", "size", "enabled", "notes", "file"}
    out += [f"{where}.{k}: unknown field" for k in item if k not in known]
    return out


def validate(doc) -> list[str]:
    """Every problem of a document (empty list = valid)."""
    if not isinstance(doc, dict):
        return ["document: must be a JSON object"]
    out = []
    if doc.get("format") != PROJECT_FORMAT:
        out.append(f"format: must be {PROJECT_FORMAT!r}")
    if doc.get("version") != VERSION:
        out.append(f"version: must be {VERSION}")
    if not isinstance(doc.get("name"), str) or not doc["name"].strip():
        out.append("name: required")
    from .graph import validate_graph
    if "graph" in doc and not validate_graph(doc["graph"]):
        out.append("graph: invalid nodes or output")
    if "terrain" in doc:
        limits = {"seed": (0,999999), "size": (257,8193), "relief": (1,9000), "roughness": (0,100), "erosion": (0,30)}
        values = doc["terrain"]
        if (not isinstance(values, dict) or not set(limits).issubset(values)
                or any(type(values[k]) is not int or not lo <= values[k] <= hi for k,(lo,hi) in limits.items())
                or values["size"] not in (257,513,1025,2049,4097,8193)):
            out.append("terrain: invalid generator settings")
    preview = doc.get("preview")
    if preview is not None and (not isinstance(preview, dict) or not set(preview) <= set(PICTURES)
                                or not all(isinstance(v, str) and len(v) <= 400_000 for v in preview.values())):
        out.append("preview: view and map must be small JPEG pictures in base64")
    items = doc.get("items")
    if not isinstance(items, list):
        return [*out, "items: must be a list"]
    seen = set()
    for i, it in enumerate(items):
        out += item_problems(it, f"items[{i}]")
        if isinstance(it, dict) and it.get("id") in seen:
            out.append(f"items[{i}].id: {it.get('id')!r} is repeated")
        if isinstance(it, dict):
            seen.add(it.get("id"))
    return out


def migrate(doc: dict) -> dict:
    """Bring an older document to ``VERSION`` (one step per version; tests keep a fixture of every old version).
    A newer document is refused: the user needs a newer app."""
    if not isinstance(doc, dict) or doc.get("format") != PROJECT_FORMAT:
        raise ProjectError(f"not a {APP_NAME} project (format must be {PROJECT_FORMAT!r})")
    v = doc.get("version")
    if not isinstance(v, int) or v < 1:
        raise ProjectError("bad version")
    if v > VERSION:
        raise ProjectError(f"this project was saved by a newer {APP_NAME} (format version {v}); update the app")
    doc = copy.deepcopy(doc)
    # while doc["version"] < VERSION: apply the step for doc["version"], then doc["version"] += 1
    return doc


def new_id(doc: dict) -> str:
    """A fresh item id (``i`` + base 36), as the page makes them (web/src/items.ts)."""
    used = {i.get("id") for i in doc.get("items", []) if isinstance(i, dict)}
    n = len(used) + 1
    while True:
        digits, k = "", n
        while k:
            k, r = divmod(k, 36)
            digits = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + digits
        if f"i{digits}" not in used:
            return f"i{digits}"
        n += 1


def unique_name(doc: dict, base: str) -> str:
    names = {str(i.get("name", "")).lower() for i in doc.get("items", [])}
    if base.lower() not in names:
        return base
    stem = re.sub(r" \d+$", "", base)
    n = 2
    while f"{stem} {n}".lower() in names:
        n += 1
    return f"{stem} {n}"


# ---- the project folder ----------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Project:
    folder: Path
    file: Path

    @property
    def assets(self) -> Path:
        return self.folder / ASSETS

    @property
    def exports(self) -> Path:
        return self.folder / EXPORTS

    def picture(self, kind: str = "view") -> Path:
        """Where the 3D picture (``view``) or the one from above (``map``) is written."""
        return self.folder / PICTURES[kind]

    def load(self) -> dict:
        if not self.file.is_file():
            raise ProjectError(f"no project at {self.file.as_posix()}", 404)
        data = read_json(self.file)
        if data is None:
            raise ProjectError(f"{self.file.name} is not valid JSON")
        doc = migrate(data)
        problems = validate(doc)
        if problems:
            raise ProjectError(f"{self.file.name}: " + "; ".join(problems[:8]))
        return doc

    def save(self, doc: dict) -> dict:
        doc = migrate(doc)
        doc["modified"] = now()
        doc["app"] = {"name": APP_NAME, "version": __version__}
        doc.setdefault("created", doc["modified"])
        problems = validate(doc)
        if problems:
            raise ProjectError("; ".join(problems[:8]))
        for sub in (ASSETS, EXPORTS):
            (self.folder / sub).mkdir(parents=True, exist_ok=True)
        from .history import snapshot
        with _writing:
            snapshot(self,doc)
            # The pictures stay until new ones are drawn (portrait.py), even when the caller did not send them back.
            if "preview" not in doc and (old := (read_json(self.file, {}) or {}).get("preview")):
                doc["preview"] = old
            write_json(self.file, self.ordered(doc))
        return doc

    @staticmethod
    def ordered(doc: dict) -> dict:
        """The pictures come early in the file, so a file manager finds them without reading all of it."""
        first = {k: doc[k] for k in ("format", "version", "preview") if k in doc}
        return first | {k: v for k, v in doc.items() if k not in first}

    def set_pictures(self, pictures: dict[str, bytes]) -> None:
        """Keep new pictures inside the document and beside it. Not a change to the project: no history entry."""
        with _writing:
            doc = self.load()
            doc["preview"] = {k: base64.b64encode(v).decode("ascii") for k, v in pictures.items()}
            write_json(self.file, self.ordered(doc))
            for kind, data in pictures.items():
                part = self.picture(kind).with_suffix(".part")
                part.write_bytes(data)
                part.replace(self.picture(kind))

    def summary(self) -> dict:
        data = read_json(self.file, {}) or {}
        try:
            modified = self.file.stat().st_mtime
        except OSError:
            modified = None
        try:
            picture = self.picture().stat().st_mtime
        except OSError:
            picture = modified if data.get("preview") else None
        return {"name": data.get("name") or self.folder.name, "folder": self.folder.as_posix(),
                "file": self.file.as_posix(), "items": len(data.get("items") or []), "modified": modified,
                "thumbnail": picture}


def at(folder: Path) -> Project:
    """The project in ``folder`` (its document is ``<folder name><PROJECT_EXT>``, or the only document inside)."""
    own = folder / f"{folder.name}{PROJECT_EXT}"
    if not own.exists() and folder.is_dir():
        found = sorted(folder.glob(f"*{PROJECT_EXT}"))
        if len(found) == 1:
            return Project(folder, found[0])
    return Project(folder, own)


def from_path(p: Path) -> Project:
    """A project from a document file or a project folder."""
    return Project(p.parent, p) if p.suffix == PROJECT_EXT else at(p)


def find_all(folder: Path) -> list[Project]:
    """Every project directly under ``folder`` (``projects/`` or ``samples/``), by name."""
    if not folder.is_dir():
        return []
    out = [at(d) for d in sorted(folder.iterdir(), key=lambda d: d.name.lower()) if d.is_dir()]
    return [p for p in out if p.file.is_file()]


def create(folder: Path, name: str, template: Project | None = None) -> tuple[Project, dict]:
    """A new project folder. ``template``: copy that project (document and files) under the new name."""
    if folder.exists() and any(folder.iterdir()):
        raise ProjectError(f"{folder.as_posix()} already exists", 409)
    proj = Project(folder, folder / f"{folder.name}{PROJECT_EXT}")
    if template is not None:
        doc = template.load()
        shutil.copytree(template.folder, folder, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(f"*{PROJECT_EXT}", EXPORTS))
        doc["name"], doc["created"] = name, now()
    else:
        doc = new_document(name)
    return proj, proj.save(doc)


def import_asset(proj: Project, source: Path, doc: dict, name: str | None = None) -> tuple[dict, dict]:
    """Copy ``source`` into ``assets/`` (a free name) and add an ``asset`` item that points to it."""
    if not source.is_file():
        raise ProjectError(f"no file at {source.as_posix()}", 404)
    proj.assets.mkdir(parents=True, exist_ok=True)
    stem, suffix = safe_name(source.stem), source.suffix.lower()
    dest = proj.assets / f"{stem}{suffix}"
    n = 2
    while dest.exists():
        dest = proj.assets / f"{stem}-{n}{suffix}"
        n += 1
    shutil.copy2(source, dest)
    item = {"id": new_id(doc), "name": unique_name(doc, (name or source.stem).strip()[:80] or "Asset"),
            "kind": "asset", "color": "violet", "size": 50, "enabled": True, "notes": "",
            "file": f"{ASSETS}/{dest.name}"}
    doc["items"].append(item)
    return doc, item
