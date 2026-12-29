"""Command line (``<slug>-cli``, ``python -m ymirland``, ``ymirland-cli.cmd`` / ``.sh``).

Every feature in ``ymirland/api.py`` is a sub-command, built from its declaration (``features.py``): the name with
dashes, its required arguments as positionals (when declared so) and everything else as ``--options``. Results are
JSON on stdout; a failure prints ``{"error", "status"}`` on stdout, the message on stderr, and exits with 1. Built-in
commands: ``serve`` (the page), ``mcp`` (the MCP server), ``manifest`` and ``call`` (the Forge app contract other apps
use, ``knowledge/product/interop.md``). Reference: ``docs/site/reference/cli.md`` (generated).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import APP_NAME, APP_SLUG, __version__, api, interop, mcp_server  # noqa: F401 - api registers the features
from .features import FEATURES, GROUPS, Context, Feature, FeatureError, run
from .home import Home, HomeError
from .tasks import follow

BUILTINS = ("serve", "mcp", "manifest", "call")


def _json_value(raw: str):
    """A JSON argument: inline JSON, or ``@file.json`` to read it from a file."""
    if raw.startswith("@"):
        raw = Path(raw[1:]).read_text(encoding="utf-8")
    try:
        return json.loads(raw)
    except ValueError as e:
        raise argparse.ArgumentTypeError(f"not JSON: {e}") from e


def _number(raw: str):
    v = float(raw)
    return int(v) if v.is_integer() else v


def _list_value(raw: str) -> list:
    """A list option: a JSON array, or words split like a shell does (``--argv="generate a.png -o out"``)."""
    import shlex

    raw = raw.strip()
    if raw.startswith("["):
        v = _json_value(raw)
        if not isinstance(v, list):
            raise argparse.ArgumentTypeError("expected a JSON array")
        return v
    return shlex.split(raw, posix=sys.platform != "win32") if sys.platform != "win32" else _split_windows(raw)


def _split_windows(raw: str) -> list:
    import shlex

    lex = shlex.shlex(raw, posix=True)
    lex.whitespace_split = True
    lex.escape = ""  # backslashes are path separators on Windows
    return list(lex)


def _add_feature(sub, feat: Feature) -> None:
    p = sub.add_parser(feat.command, help=feat.summary["en"], description=feat.summary["en"])
    p.set_defaults(_feature=feat.name)
    for key, sch in feat.params.items():
        t = sch.get("type")
        kw: dict = {"help": sch.get("description", "")}
        if "enum" in sch:
            kw["choices"] = sch["enum"]
        if t == "integer":
            kw["type"] = int
        elif t == "number":
            kw["type"] = _number
        elif t in ("object",):
            kw["type"] = _json_value
            kw["metavar"] = "JSON"
        if key in feat.positional:
            if t == "array":
                kw["nargs"] = "+"
            p.add_argument(key, **kw)
            continue
        flag = "--" + key.replace("_", "-")
        if t == "boolean":
            p.add_argument(flag, dest=key, action=argparse.BooleanOptionalAction, default=None, help=kw["help"])
        elif t == "array":
            p.add_argument(flag, dest=key, type=_list_value, default=None, metavar="LIST",
                           help=kw["help"] + ' (a JSON array, or words: --%s="a b c")' % flag[2:])
        else:
            p.add_argument(flag, dest=key, default=None, **kw)


def build_parser(prog: str = APP_SLUG) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=prog, description=f"{APP_NAME} command line. Every command prints JSON.",
        epilog="Feature groups: " + "; ".join(f"{g['en']}" for g in GROUPS.values()))
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    parser.add_argument("--home", metavar="DIR", help="app folder for this run (default: the saved one, else "
                                                     f"<Documents>/{APP_NAME})")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    p = sub.add_parser("serve", help="run the local page server (127.0.0.1 only)")
    from . import server

    p.add_argument("--port", type=int, default=server.DEFAULT_PORT, help=f"port (default {server.DEFAULT_PORT}; 0 = any free port)")
    p.add_argument("--open", action="store_true", help="open the page in the default browser")
    p.add_argument("--app", action="store_true", help="open the page in a chromeless Edge/Chrome app window")

    p = sub.add_parser("mcp", help="run the MCP server (stdio by default, or HTTP)")
    p.add_argument("--transport", choices=["stdio", "http"], default="stdio", help="stdio (default) or http")
    p.add_argument("--host", default="127.0.0.1", help="HTTP: address to listen on (default 127.0.0.1; any other "
                                                       "needs a token)")
    p.add_argument("--port", type=int, default=mcp_server.DEFAULT_PORT,
                   help=f"HTTP: port (default {mcp_server.DEFAULT_PORT}; 0 = any free port)")
    p.add_argument("--token", help=f"HTTP: require 'Authorization: Bearer TOKEN' (or set {APP_SLUG.upper()}_MCP_TOKEN)")
    p.add_argument("--allow", action="append", default=[], metavar="DIR",
                   help="another folder the tools may read and write (repeatable)")

    sub.add_parser("manifest", help="print this app's manifest: name, version and features (Forge app contract)")

    p = sub.add_parser("call", help="run one feature with JSON arguments (Forge app contract)")
    p.add_argument("name", help="feature name, e.g. list_projects")
    p.add_argument("--args", type=_json_value, default={}, metavar="JSON", help="arguments as JSON or @file.json")

    for feat in FEATURES.values():
        _add_feature(sub, feat)
    return parser


def _print(obj) -> None:
    sys.stdout.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _utf8_streams() -> None:
    """JSON for programs: UTF-8 whatever the system code page (Windows pipes default to cp1252)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass


def main(argv: list[str] | None = None, prog: str = APP_SLUG) -> int:
    _utf8_streams()
    parser = build_parser(prog)
    args = parser.parse_args(argv)
    try:
        home = Home(args.home)
    except HomeError as e:
        print(str(e), file=sys.stderr)
        return 1
    interop.register_self(home)
    if args.command == "serve":
        from . import server

        server.serve(port=args.port, open_browser=args.open, app=args.app, home=home)
        return 0
    if args.command == "mcp":
        from . import mcp_server

        return mcp_server.main(home, transport=args.transport, host=args.host, port=args.port, token=args.token,
                               allow=args.allow)
    if args.command == "manifest":
        _print(interop.manifest([f.manifest() for f in FEATURES.values()]))
        return 0
    if args.command == "call":
        name, arguments, caller = args.name, args.args, "app"
        if not isinstance(arguments, dict):
            print("--args must be a JSON object", file=sys.stderr)
            return 2
    else:
        name, caller = args._feature, "cli"
        arguments = {k: getattr(args, k) for k in FEATURES[name].params if getattr(args, k, None) is not None}
    ctx = Context(home, caller=caller)
    try:
        # The stages of a long command go to stderr: stdout keeps only the JSON.
        with follow(ctx.task, lambda line, *_: print(line, file=sys.stderr, flush=True)):
            result = run(ctx, name, arguments)
        _print(result)
        return 0
    except KeyboardInterrupt:
        print(f"{prog}: stopped", file=sys.stderr)
        return 130
    except FeatureError as e:
        _print({"error": str(e), "status": e.status})
        print(f"{prog}: {e}", file=sys.stderr)
        return 1
