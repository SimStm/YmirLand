"""Progress and cancellation of an extract, and which sources can cover an area. No network."""
import io
import time

import pytest
from PIL import Image

import ymirland.api  # noqa: F401  (registers features)
from ymirland import geography
from ymirland.features import Context, FeatureError, run
from ymirland.home import Home
from ymirland.tasks import Cancelled, Task, follow

BOX = {"south": 47.0, "west": 10.0, "north": 47.2, "east": 10.3}


@pytest.fixture
def ctx(tmp_path):
    home = Home(tmp_path / "home")
    home.ensure()
    return Context(home)


def tile():
    out = io.BytesIO()
    Image.new("RGB", (256, 256), (130, 20, 0)).save(out, "PNG")
    return out.getvalue()


def test_an_extract_goes_through_its_stages(ctx, monkeypatch):
    seen = []
    step = ctx.task.step
    monkeypatch.setattr(ctx.task, "step", lambda stage, total=0: (seen.append((stage, total)), step(stage, total)))
    monkeypatch.setattr(geography, "fetch", lambda *a, **k: tile())
    geography.extract(ctx, zoom=11, **BOX)
    assert list(dict.fromkeys(s for s, _ in seen)) == ["elevation", "imagery", "package"]
    assert dict(seen)["elevation"] == dict(seen)["imagery"] > 1  # the last call of each stage counts its tiles
    assert ctx.task.stages == ("elevation", "imagery", "package")


def test_cancel_during_the_vectors_tries_no_other_server(ctx, monkeypatch):
    asked = []

    def fetch(ctx, url, *a, **k):
        if "overpass" in url or "/api/0.6/" in url:
            asked.append(url)
            ctx.task.cancel()
            raise OSError("down")
        return tile()
    monkeypatch.setattr(geography, "fetch", fetch)
    with pytest.raises(Cancelled):
        geography.extract(ctx, south=47.0, west=10.0, north=47.01, east=10.01, zoom=14, vectors=True)
    assert len(asked) == 1


def test_a_cancelled_task_downloads_nothing(ctx, monkeypatch):
    monkeypatch.setattr(geography, "urlopen", lambda *a, **k: pytest.fail("network used"))
    ctx.task.cancel()
    with pytest.raises(Cancelled):
        geography.fetch(ctx, "https://example.invalid/a")


def possible(ctx, south, west):
    found = run(ctx, "area_sources", {"south": south, "west": west, "north": south+.02, "east": west+.02})
    return {s["id"] for group in found.values() for s in group if s["possible"] and not s["worldwide"]}


def test_sources_by_area(ctx):
    assert possible(ctx, -23.55, -46.67) == {"geosampa"}  # São Paulo
    assert possible(ctx, -22.95, -43.2) == set()  # Rio de Janeiro
    assert possible(ctx, 37.75, -122.45) == {"usgs3dep", "naip"}
    assert {"ahn", "pdok"} <= possible(ctx, 52.37, 4.89)
    assert {"bavaria", "bavaria_dop"} <= possible(ctx, 48.14, 11.57)
    assert possible(ctx, 21.3, -157.86) == {"usgs3dep", "naip"}  # Honolulu
    assert possible(ctx, -21.1, 55.5) == {"ign", "ign_ortho"}  # Réunion
    found = run(ctx, "area_sources", BOX)
    assert {s["id"] for s in found["elevation"] if s["needs_key"]} == {"maptiler", "opentopography"}
    with pytest.raises(FeatureError):
        run(ctx, "area_sources", {**BOX, "north": 40.0})


def test_follow_tells_every_stage_once_it_changes():
    task, lines = Task(), []
    task.plan("elevation", "vectors", "city")
    with follow(task, lambda line, units, total: lines.append((line, units, total)), every=60, look=.01):
        task.step("elevation", 3)
        task.tick()
        time.sleep(.1)
        task.tick()
        task.tick()
        task.skip("vectors")
        task.step("city")
        time.sleep(.1)
    said = [line for line, *_ in lines]
    assert said[0].startswith("elevation: running")
    assert any(x.startswith("elevation: done 3 of 3") for x in said)
    assert any(x.startswith("vectors: skipped") for x in said)
    assert said[-1].startswith("city: done")
    assert [u for _, u, _ in lines] == sorted(u for _, u, _ in lines)
