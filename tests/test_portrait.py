"""The pictures of a project: drawn by the core, kept in the document, never in its history."""
import base64
import io
import json

import numpy as np
import pytest
from PIL import Image

from ymirland import api, history, portrait  # noqa: F401 (registers the features)
from ymirland.features import Context, run as call
from ymirland.home import Home

HILL = {"nodes": [{"op": "mountain", "amount": 50}, {"op": "colorYL", "a": 0, "amount": 50}], "output": 0}


@pytest.fixture
def ctx(tmp_path):
    home = Home(tmp_path/"home")
    home.ensure()
    return Context(home)


def saved(ctx, graph=HILL, **options):
    doc = call(ctx, "new_project", {"name": "Hill"})["document"]
    return call(ctx, "save_project", {"project": "Hill", "document": {**doc, "graph": graph}, **options})


def opened(data):
    return Image.open(io.BytesIO(data))


def test_every_save_draws_both_pictures(ctx):
    answer = saved(ctx)
    assert "preview" not in answer["document"] and answer["project"]["thumbnail"]
    proj = ctx.project("Hill")
    raw = proj.file.read_text(encoding="utf-8")
    doc = json.loads(raw)
    assert list(doc)[:3] == ["format", "version", "preview"]  # a file manager reads only the beginning
    for kind, size in (("view", portrait.VIEW), ("map", portrait.MAP)):
        data = base64.b64decode(doc["preview"][kind])
        assert opened(data).size == size and data == proj.picture(kind).read_bytes()
    assert not history.records(proj, "versions") or all(
        "preview" not in history.revision(proj, r["id"]) for r in history.records(proj, "versions"))


def test_pictures_stay_until_the_next_drawing(ctx):
    doc = saved(ctx)["document"]
    proj = ctx.project("Hill")
    before = proj.load()["preview"]
    call(ctx, "save_project", {"project": "Hill", "document": doc, "thumbnail": False})
    assert proj.load()["preview"] == before
    changed = {**doc, "graph": {**HILL, "nodes": [{"op": "crater", "amount": 50}, HILL["nodes"][1]]}}
    call(ctx, "save_project", {"project": "Hill", "document": changed, "thumbnail": False})
    assert proj.load()["preview"] == before
    call(ctx, "project_thumbnail", {"project": "Hill"})
    assert proj.load()["preview"] != before


def test_a_failed_picture_does_not_lose_the_save(ctx):
    answer = saved(ctx, {"nodes": [{"op": "erodeYL", "amount": 50}], "output": 0})
    assert "Connect" in answer["thumbnail_error"] and answer["project"]["thumbnail"] is None
    assert ctx.project("Hill").load()["graph"]["nodes"]


def test_the_place_is_always_the_same_and_colours_lie_on_their_relief(ctx):
    draw = lambda output: portrait.pictures(ctx, {"graph": {**HILL, "output": output}})  # noqa: E731
    hill, painted = draw(0), draw(1)
    assert hill == draw(0) and hill != painted
    shape = lambda data: np.asarray(opened(data).convert("L"), np.float32)  # noqa: E731
    corner = np.s_[-60:, :]  # the block's near corner is drawn in the same pixels
    assert np.abs(shape(hill["view"])[corner]-shape(painted["view"])[corner]).mean() < 12
    flat = portrait.view(np.zeros((65, 65), np.float32), np.ones((65, 65, 3)), np.ones((65, 65, 3)))
    assert flat.shape == (portrait.VIEW[1], portrait.VIEW[0], 3) and np.isfinite(flat).all()


def test_width_changes_the_relief_only(ctx):
    y = np.random.default_rng(1).random((65, 65)).astype(np.float32)*600
    assert portrait.scene(y, 2000).max() == pytest.approx(.6, abs=.01)
    assert portrait.scene(y, 200000).max() == pytest.approx(.16)  # lifted, or a wide region would look flat
    assert portrait.scene(y, 100).max() == pytest.approx(.85)
