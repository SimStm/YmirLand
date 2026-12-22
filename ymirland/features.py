"""The feature registry: every thing the app can do is declared once here and reached from every front end.

A *feature* is a function ``fn(ctx, args) -> dict`` with a name, a JSON Schema for its arguments and a summary in
English and Portuguese. From that one declaration:

- the CLI gets a sub-command (``<slug>-cli <name-with-dashes> ...``) and ``<slug>-cli call <name> --args JSON``;
- the MCP server gets a tool (``tools/list``, ``tools/call``) with the same name and schema;
- the page calls it through ``POST /api/call/<name>``;
- another Forge app calls it through this app's CLI (``knowledge/product/interop.md``);
- the documentation gets its CLI and MCP reference pages (``scripts/docs_reference.py``).

So a feature cannot exist in one front end only (``knowledge/rules/features-everywhere.md``). The app's features live in
``ymirland/api.py``; this module holds only the machinery.
"""
from __future__ import annotations

import difflib
import os
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import project
from .home import Home, is_abs
from .tasks import Task

Text = dict  # {"en": ..., "pt": ...}


class FeatureError(Exception):
    """A feature could not do what was asked. ``status`` maps to HTTP (400 bad input, 403 refused, 404 missing,
    409 conflict, 500 failure); the MCP server reports it as a tool error the model can fix."""

    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


@dataclass
class Context:
    """Who is calling and which folders they may touch.

    ``unrestricted``: any path on this computer (the CLI and the page: the user is at the keyboard). The MCP server and
    calls from other apps are restricted to the app folder and the ``allow`` folders."""

    home: Home
    caller: str = "cli"  # cli | ui | mcp | app
    allow: list[Path] = field(default_factory=list)
    unrestricted: bool = True
    task: Task = field(default_factory=Task)

    def roots(self) -> list[Path]:
        return [self.home.path, *self.allow]

    def path(self, raw: Any, *, what: str = "path", must_exist: bool = False) -> Path:
        """A path argument: relative to the app folder, or absolute (inside the allowed folders unless unrestricted)."""
        if not isinstance(raw, str) or not raw.strip():
            raise FeatureError(f"missing {what}")
        raw = raw.strip()
        p = Path(raw).expanduser().resolve() if is_abs(raw) else (self.home.path / raw).resolve()
        if not self.unrestricted and not any(p == r or r in p.parents for r in (x.resolve() for x in self.roots())):
            allowed = ", ".join(r.as_posix() for r in self.roots())
            raise FeatureError(f"{what} {p.as_posix()} is outside the allowed folders ({allowed}); "
                               "start the server with --allow DIR to open another folder", 403)
        if must_exist and not p.exists():
            raise FeatureError(f"{what} not found: {p.as_posix()}", 404)
        return p

    def project(self, ref: Any) -> project.Project:
        """A project from a name (``projects/<name>``), a project folder or a document file."""
        if not isinstance(ref, str) or not ref.strip():
            raise FeatureError("missing project")
        ref = ref.strip()
        if not is_abs(ref) and "/" not in ref and "\\" not in ref and not ref.endswith(project.PROJECT_EXT):
            p = self.home.projects / ref
            if not p.is_dir() and (self.home.samples / ref).is_dir():
                p = self.home.samples / ref
        else:
            p = self.path(ref, what="project")
        proj = project.from_path(p)
        if not proj.file.is_file():
            raise FeatureError(f"no project at {proj.file.as_posix()} (list them with list_projects)", 404)
        return proj


@dataclass
class Feature:
    name: str
    group: str
    title: Text
    summary: Text
    fn: Callable[[Context, dict], dict]
    params: dict = field(default_factory=dict)
    required: tuple = ()
    positional: tuple = ()
    read_only: bool = False
    destructive: bool = False
    example: str = ""  # one CLI example, shown in the docs (without the program name)
    cancellable: bool = False  # follows ctx.task and changes nothing the user keeps before it ends

    @property
    def command(self) -> str:
        """The CLI sub-command: the name with dashes."""
        return self.name.replace("_", "-")

    def input_schema(self, *, docs: bool = False) -> dict:
        """The JSON Schema of the arguments. ``docs``: keep the ``x-pt`` Portuguese descriptions."""
        props = {k: (v if docs else strip_extensions(v)) for k, v in self.params.items()}
        out: dict = {"type": "object", "properties": props, "additionalProperties": False}
        if self.required:
            out["required"] = list(self.required)
        return out

    def listing(self) -> dict:
        """The MCP ``tools/list`` entry."""
        return {"name": self.name, "title": self.title["en"], "description": self.summary["en"],
                "inputSchema": self.input_schema(),
                "annotations": {"title": self.title["en"], "readOnlyHint": self.read_only,
                                "destructiveHint": self.destructive, "openWorldHint": False}}

    def manifest(self) -> dict:
        """This feature in the app manifest other Forge apps read (``<slug>-cli manifest``)."""
        return {"name": self.name, "command": self.command, "group": self.group, "title": self.title,
                "summary": self.summary, "input_schema": self.input_schema(), "read_only": self.read_only}


FEATURES: dict[str, Feature] = {}
GROUPS: dict[str, Text] = {}


def group(key: str, en: str, pt: str) -> str:
    """Declare a group of features (CLI help, docs sections)."""
    GROUPS[key] = {"en": en, "pt": pt}
    return key


def feature(name: str, *, group: str, title: tuple[str, str], summary: tuple[str, str], params: dict | None = None,
            required: tuple = (), positional: tuple = (), read_only: bool = False, destructive: bool = False,
            example: str = "", cancellable: bool = False):
    """Register ``fn(ctx, args) -> dict`` as a feature. ``title`` / ``summary``: (English, Portuguese)."""

    def deco(fn):
        if name in FEATURES:
            raise ValueError(f"feature {name!r} declared twice")
        FEATURES[name] = Feature(name, group, {"en": title[0], "pt": title[1]}, {"en": summary[0], "pt": summary[1]},
                                 fn, dict(params or {}), tuple(required), tuple(positional), read_only, destructive,
                                 example, cancellable)
        return fn

    return deco


def run(ctx: Context, name: str, args: dict | None = None) -> dict:
    """Validate the arguments and run one feature (every front end goes through here)."""
    feat = FEATURES.get(name)
    if feat is None:
        near = difflib.get_close_matches(name, list(FEATURES), n=3)
        raise FeatureError(f"unknown feature {name!r}" + (f" (did you mean {', '.join(near)}?)" if near else ""), 404)
    args = {} if args is None else args
    problems = schema_problems(args, feat.input_schema())
    if problems:
        raise FeatureError(f"invalid arguments for {name}: " + "; ".join(problems[:10]))
    try:
        return feat.fn(ctx, args)
    except project.ProjectError as e:
        raise FeatureError(str(e), e.status) from e
    except OSError as e:
        raise FeatureError(f"{e.strerror or e}: {getattr(e, 'filename', '') or ''}".rstrip(": "), 500) from e


# ---- JSON Schema helpers ---------------------------------------------------------------------------------------------


def strip_extensions(schema):
    """The schema without our ``x-*`` keys (documentation only)."""
    if isinstance(schema, dict):
        return {k: strip_extensions(v) for k, v in schema.items() if not k.startswith("x-")}
    if isinstance(schema, list):
        return [strip_extensions(v) for v in schema]
    return schema


def _d(en: str, pt: str, **kw) -> dict:
    return {"description": en, "x-pt": pt, **kw}


def s(en: str, pt: str, **kw) -> dict:
    return {"type": "string", **_d(en, pt, **kw)}


def b(en: str, pt: str, default: bool | None = None) -> dict:
    return {"type": "boolean", **_d(en, pt), **({"default": default} if default is not None else {})}


def i(en: str, pt: str, **kw) -> dict:
    return {"type": "integer", **_d(en, pt, **kw)}


def n(en: str, pt: str, **kw) -> dict:
    return {"type": "number", **_d(en, pt, **kw)}


def arr(items: dict, en: str, pt: str, **kw) -> dict:
    return {"type": "array", "items": items, **_d(en, pt, **kw)}


def obj(en: str, pt: str, props: dict | None = None, **kw) -> dict:
    out = {"type": "object", **_d(en, pt, **kw)}
    if props is not None:
        out["properties"] = props
    return out


def schema_problems(value: Any, schema: dict, path: str = "") -> list[str]:
    """Problems of ``value`` against the subset of JSON Schema the features use (type, enum, minimum, maximum,
    pattern, minLength, maxLength, items, minItems, maxItems, required, properties, additionalProperties: false)."""
    types = schema.get("type")
    types = [types] if isinstance(types, str) else (types or [])
    where = path or "arguments"
    if types:
        py = {"string": str, "boolean": bool, "array": list, "object": dict, "null": type(None)}
        ok = False
        for t in types:
            if t == "number":
                ok = ok or (isinstance(value, (int, float)) and not isinstance(value, bool))
            elif t == "integer":
                ok = ok or (isinstance(value, int) and not isinstance(value, bool))
            elif isinstance(value, py[t]):
                ok = True
        if not ok:
            return [f"{where}: expected {' or '.join(types)}, got {type(value).__name__}"]
    out: list[str] = []
    if "enum" in schema and value not in schema["enum"]:
        out.append(f"{where}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            out.append(f"{where}: {value} is below the minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            out.append(f"{where}: {value} is above the maximum {schema['maximum']}")
    if isinstance(value, str):
        if "pattern" in schema and not re.search(schema["pattern"], value):
            out.append(f"{where}: {value!r} is not valid (pattern {schema['pattern']})")
        if "minLength" in schema and len(value) < schema["minLength"]:
            out.append(f"{where}: must not be empty")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            out.append(f"{where}: at most {schema['maxLength']} characters")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            out.append(f"{where}: needs at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            out.append(f"{where}: allows at most {schema['maxItems']} item(s)")
        if "items" in schema:
            for k, v in enumerate(value):
                out += schema_problems(v, schema["items"], f"{path}[{k}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for r in schema.get("required", []):
            if r not in value:
                out.append(f"{(path + '.') if path else ''}{r}: required")
        for k, v in value.items():
            sub = f"{path}.{k}" if path else k
            if k in props:
                out += schema_problems(v, props[k], sub)
            elif schema.get("additionalProperties") is False:
                near = difflib.get_close_matches(k, list(props), n=1)
                out.append(f"{sub}: unknown property" + (f" (did you mean {near[0]!r}?)" if near else
                                                         f"; allowed: {sorted(props)}"))
    return out


def env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on")
