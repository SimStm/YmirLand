"""The starting points of the library: valid documents that build, each with its picture."""
import json
from pathlib import Path

import numpy as np
import pytest

from ymirland.project import new_document, validate
from ymirland.terrain import evaluate

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = json.loads((ROOT/"web"/"src"/"templates.json").read_text(encoding="utf-8"))
DEFAULTS = {"seed": 42, "size": 257, "relief": 600, "roughness": 60, "erosion": 4}


@pytest.mark.parametrize("template", TEMPLATES, ids=lambda t: t["id"])
def test_template_is_valid_and_builds(template):
    terrain = {**DEFAULTS, **template.get("terrain", {})}
    assert "size" not in template.get("terrain", {}), "the resolution belongs to the user"
    assert validate({**new_document("Template"), "graph": template["graph"], "terrain": terrain}) == []
    assert (ROOT/"web"/"public"/"templates"/f"{template['id']}.jpg").is_file()
    field, _, kind = evaluate(template["graph"], render="fields", **terrain)
    assert kind == "h" and np.isfinite(field).all() and np.ptp(field) > 50
