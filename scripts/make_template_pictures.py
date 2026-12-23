"""Pictures of the starting points (web/src/templates.json) for the welcome window: python scripts/make_template_pictures.py"""
import json
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ymirland.portrait import pictures  # noqa: E402


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT/"web"/"public"/"templates"
    folder.mkdir(parents=True, exist_ok=True)
    ctx = SimpleNamespace(home=SimpleNamespace(path=ROOT/".cache"))
    for template in json.loads((ROOT/"web"/"src"/"templates.json").read_text(encoding="utf-8")):
        start = time.perf_counter()
        made = pictures(ctx, {"graph": template["graph"], "terrain": template.get("terrain", {})})
        (folder/f"{template['id']}.jpg").write_bytes(made["view"])
        if len(sys.argv) > 1:
            (folder/f"{template['id']}-map.jpg").write_bytes(made["map"])
        print(template["id"], {k: len(v) for k, v in made.items()}, round(time.perf_counter()-start, 2), "s")


if __name__ == "__main__":
    main()
