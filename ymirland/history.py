"""Project-local version records and build diagnostics."""
import re
import time
import uuid

from .home import read_json, write_json
from .project import ProjectError, migrate, now, validate


def directory(project, kind):
    root = project.folder.resolve()
    folder = root / ".ymirland-history" / kind
    if folder.resolve() != folder or folder.is_symlink() or folder.parent.is_symlink():
        raise ProjectError("History must stay inside the project folder")
    return folder


def key():
    return f"{time.time_ns()}-{uuid.uuid4().hex[:12]}"


def snapshot(project, doc):
    if not project.file.is_file():
        return
    old = project.load()
    old.pop("preview",None)
    def content(data):
        return {k:v for k,v in data.items() if k not in ("modified","app","preview")}
    if content(old)==content(doc):
        return
    folder = directory(project,"versions")
    identity = key()
    nodes = old.get("graph",{}).get("nodes",[])
    summary = {"id":identity,"time":now(),"nodes":len(nodes),"items":len(old["items"]),
               "seed":old.get("terrain",{}).get("seed",42),"size":old.get("terrain",{}).get("size",513),
               "output":nodes[old["graph"]["output"]]["op"] if nodes else "ridges"}
    write_json(folder/(identity+".snapshot"),old)
    write_json(folder/(identity+".json"),summary)


def records(project, kind):
    folder = directory(project,kind)
    entries = []
    for path in sorted(folder.glob("*.json"),reverse=True):
        if path.is_symlink() or not re.fullmatch(r"[0-9]+-[a-f0-9]{12}",path.stem):
            continue
        entry = read_json(path)
        if isinstance(entry,dict) and entry.get("id")==path.stem:
            entries.append(entry)
    return entries


def revision(project, identity):
    if not re.fullmatch(r"[0-9]+-[a-f0-9]{12}",identity):
        raise ProjectError("Invalid revision identifier")
    path = directory(project,"versions")/(identity+".snapshot")
    if path.is_symlink() or not path.is_file():
        raise ProjectError("Revision not found",404)
    doc = migrate(read_json(path))
    errors = validate(doc)
    if errors:
        raise ProjectError("; ".join(errors[:8]))
    return doc
