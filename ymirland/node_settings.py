"""Named settings of the newer nodes. ``node_settings.json`` is the only list: the page reads the same file."""
import json
from pathlib import Path

_file = json.loads((Path(__file__).parent / "node_settings.json").read_text(encoding="utf-8"))
SETTINGS = _file["settings"]
# Maps a simulation leaves besides its height. A ``tapYL`` node reads one of them.
TAPS = _file["taps"]


def valid(node):
    chosen = node.get("set", {})
    known = SETTINGS.get(node["op"], {})
    if not isinstance(chosen, dict) or not chosen.keys() <= known.keys():
        return False
    for name, value in chosen.items():
        rule = known[name]
        if "choices" in rule:
            if value not in rule["choices"]:
                return False
        elif type(value) is not int or not rule["min"] <= value <= rule["max"]:
            return False
    return True


def settings(node):
    """The node's settings with defaults filled in."""
    return {k: v["default"] for k, v in SETTINGS[node["op"]].items()} | node.get("set", {})
