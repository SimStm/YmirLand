"""The graphics card does the same steps as the processor. Without a card these tests are skipped: nothing depends on it."""
import os

import numpy as np
import pytest

from ymirland import erosion, gpu, simulation, terrain
from ymirland.node_settings import settings
from ymirland.surface import noise


@pytest.fixture
def both(monkeypatch):
    """Runs the same work on the processor and on the card."""
    if os.environ.get("CI"):
        pytest.skip("the virtual cards of build servers are not the ones people have")
    monkeypatch.setattr(gpu, "_off", False)
    if gpu._card is None:
        monkeypatch.setattr(gpu, "_tried", False)
    if gpu.card() is None:
        pytest.skip("no graphics card")

    def run(work):
        monkeypatch.setattr(gpu, "_off", True)
        slow = work()
        monkeypatch.setattr(gpu, "_off", False)
        fast = work()
        assert gpu.card() is not None, "the card gave up"
        return slow, fast
    return run


def hills(n=257, seed=3):
    return noise(n, 3, seed, 8, .5).astype(np.float32)


def near(a, b, mean, most):
    span = max(float(np.ptp(a)), 1e-9)
    gap = np.abs(a-b)/span
    assert gap.mean() < mean and gap.max() < most, (float(gap.mean()), float(gap.max()))


def test_every_kernel_compiles(both):
    for name in gpu.KERNELS:
        gpu.card().pipeline(name)


def test_slopes_agree(both):
    h = hills()
    near(*both(lambda: erosion.slip(h, 1.2, 40)), 1e-6, 1e-4)
    near(*both(lambda: terrain.relax((h*900).copy(), 30)), 1e-6, 1e-4)
    near(*both(lambda: simulation.slide(h*900, .7, 20, None)), 1e-6, 1e-4)
    near(*both(lambda: simulation.slide(h*900, .7, 20, h)), 1e-6, 1e-4)
    loose = np.full_like(h, .02)
    near(*both(lambda: erosion.settle(h, loose, .9, 30)), 1e-4, 1e-2)


@pytest.mark.parametrize("rain", [.05, None])
def test_water_agrees(both, rain):
    h = hills()*300

    def work():
        maps = {k: np.zeros_like(h) for k in ("wear", "deposits")}
        out = simulation.hydro(h, h/6000 if rain is None else rain, 24, .5, .04, activity=maps)
        return out[:4], maps
    (slow, a), (fast, b) = both(work)
    near(slow[0], fast[0], 1e-6, 1e-4)
    for x, y in [*zip(slow[1:], fast[1:]), *((a[k], b[k]) for k in a)]:
        near(x, y, 1e-4, 1e-2)


@pytest.mark.parametrize("style", ["valleys", "threads"])
def test_rivers_agree(both, style):
    h = hills()*600
    node = {"op": "erodeYL", "amount": 50}
    s = {**settings(node), "style": style}
    (slow, a), (fast, b) = both(lambda: erosion.erode(h, 50, 12, s, None, 7))
    near(slow, fast, 2e-3, .1)
    assert abs(slow.mean()-fast.mean()) < 1e-3*np.ptp(slow)
    for k in a:
        assert np.corrcoef(a[k].ravel(), b[k].ravel())[0, 1] > .98, k


def test_snow_agrees(both):
    h = hills()*600
    s = settings({"op": "snowfieldYL", "amount": 60})
    (slow, _), (fast, _) = both(lambda: erosion.snow(h, 60, 12, s, None))
    near(slow, fast, 1e-5, 1e-2)


def test_large_grids_draw_the_same_routes(both, monkeypatch):
    """Above 2049 the chances come from a hash that both sides compute."""
    n = 2561
    w = np.add.outer(np.arange(n), np.arange(n)).astype(np.float32)/n+hills(n)*.2
    to, _ = erosion.routes(w, np.random.default_rng(5), 5, 2)
    c = gpu.card()
    _, there, _ = c.follow(n, c.send(w), c.send(w), 5, 0, np.random.default_rng(5), 2)
    found = c.fetch(there, n, np.uint32).ravel()
    found = np.where(found == 0xffffffff, np.arange(n*n), found)
    c.forget()
    assert (found != to).mean() < 1e-4


def test_a_card_that_fails_leaves_the_work_to_the_processor(monkeypatch):
    class Broken:
        largest = 1 << 40

        def slip(self, *args):
            raise RuntimeError("out of memory")

    h = hills()
    monkeypatch.setattr(gpu, "_off", True)
    wanted = erosion.slip(h, 1.2, 5)
    monkeypatch.setattr(gpu, "_off", False)
    monkeypatch.setattr(gpu, "_tried", True)
    monkeypatch.setattr(gpu, "_card", Broken())
    monkeypatch.setattr(gpu, "_why", "")
    assert np.array_equal(erosion.slip(h, 1.2, 5), wanted)
    assert gpu.status() == {"enabled": True, "available": False, "name": None, "reason": "out of memory"}


def test_the_same_dice_after_a_failure():
    rng = np.random.default_rng(1)
    before = rng.bit_generator.state

    class Broken:
        largest = 1 << 40

    def work(card):
        rng.random(10)
        raise RuntimeError
    kept = gpu._card, gpu._tried, gpu._off
    try:
        gpu._card, gpu._tried, gpu._off = Broken(), True, False
        assert gpu.attempt(1025, work, 4, rng) is None
    finally:
        gpu._card, gpu._tried, gpu._off = kept
    assert rng.bit_generator.state == before
