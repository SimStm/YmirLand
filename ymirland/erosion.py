"""River erosion over a pyramid of grids, and snow that settles, slides, drifts and melts.

Heights are worked on as a fraction of their own range over a square of side 1, so a result does not depend on units.
The same seed gives the same result. Both functions return the new height and the maps they leave (0 to 1).
"""
import numpy as np
from PIL import Image

NEIGHBOURS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))


def shift(field, dy, dx, fill):
    """The value of the neighbour at (dy, dx), or ``fill`` outside."""
    out = np.full_like(field, fill)
    n, m = field.shape
    out[max(0, -dy):n-max(0, dy), max(0, -dx):m-max(0, dx)] = field[max(0, dy):n-max(0, -dy), max(0, dx):m-max(0, -dx)]
    return out


def drain(h, start, sweeps):
    """Raise pits to their outlet (Planchon and Darboux), so that water always finds an edge."""
    w = np.maximum(h, start)
    w[0], w[-1], w[:, 0], w[:, -1] = h[0], h[-1], h[:, 0], h[:, -1]
    for _ in range(sweeps):
        low = np.pad(w, 1, constant_values=np.inf)
        best = np.minimum.reduce([low[1+dy:1+dy+len(h), 1+dx:1+dx+len(h)] for dy, dx in NEIGHBOURS])
        new = np.maximum(h, np.minimum(w, best+1e-6))
        if np.array_equal(new, w):
            break
        w = new
    return w


def routes(w, rng, follow=5):
    """One receiver per cell, chosen among the lower neighbours with a chance that grows with the slope.

    A fixed steepest neighbour draws straight lines along the grid; a weighted draw, repeated, does not."""
    n = len(w)
    index = np.arange(n*n, dtype=np.int32).reshape(n, n)
    best = np.full((n, n), -np.inf, np.float32)
    target = index.copy()
    length = np.ones((n, n), np.float32)
    for dy, dx in NEIGHBOURS:
        far = (dy*dy+dx*dx)**.5
        slope = (w-shift(w, dy, dx, np.inf))/far
        with np.errstate(divide="ignore", invalid="ignore"):
            chance = np.where(slope > 0, follow*np.log(slope)-np.log(rng.standard_exponential(w.shape, np.float32)), -np.inf)
        better = chance > best
        best[better] = chance[better]
        target[better] = index[better]+dy*n+dx
        length[better] = far
    return target.ravel(), length.ravel()


def ranks(target):
    """Cells grouped by their distance to an outlet: ``[outlets, next, ...]``."""
    jump = target.copy()
    depth = (jump != np.arange(len(jump))).astype(np.int32)
    while True:
        more = depth[jump]
        if not more.any():
            break
        depth += more
        jump = jump[jump]
    order = np.argsort(depth, kind="stable")
    return np.split(order, np.cumsum(np.bincount(depth))[:-1])


def carve(h, start, steps, s, strength, rng):
    """Cut valleys and lay the sediment down on one grid. Returns height, and the three maps."""
    from .surface import blur
    n = len(h)
    flow, wear, laid = (np.zeros(n*n, np.float32) for _ in range(3))
    deposit = s["deposit"]/100
    # Plains have no force to dig with: without this, water draws loose threads over flat ground.
    force = np.clip(np.hypot(*np.gradient(blur(h, max(1, n*.012)), 1/(n-1)))*3, .04, 1).ravel()
    power = .32+.22*s["downcut"]/100
    limit = (.8+4.5*s["angle"]/100)/(n-1)
    # Water gathers for a while before it can dig: slopes between channels stay smooth.
    spring = 2+.00012*n*n*(1.3-s["detail"]/100)
    for step in range(steps):
        w = drain(h, start, 24 if step == 0 else 6)
        start = w
        target, length = routes(w, rng, 2.5 if n < 200 else 4)
        levels = ranks(target)
        area = np.ones(n*n, np.float32)
        for cells in levels[:0:-1]:
            np.add.at(area, target[cells], area[cells])
        bed = h.ravel().copy()
        old = bed.copy()
        # Implicit stream power: stable for any step, because each cell only moves towards its receiver.
        gain = strength*np.maximum((area-spring)/(n*n), 0)**power*(n-1)/length/steps*force
        for cells in levels[1:]:
            low = np.minimum(bed[target[cells]], bed[cells])
            bed[cells] = (bed[cells]+gain[cells]*low)/(1+gain[cells])
        cut = old-bed
        if deposit:
            # What was cut travels down and settles where the water slows: gentle ground with much water.
            slope = np.maximum(bed-bed[target], 0)*(n-1)/length
            calm = deposit*.5/(1+slope*7)*np.minimum(1, area/12)
            load = cut.copy()
            for cells in levels[:0:-1]:
                settled = load[cells]*calm[cells]
                room = np.maximum(old[cells]-bed[cells], 0)+.004
                settled = np.minimum(settled, room)
                bed[cells] += settled
                laid[cells] += settled
                np.add.at(load, target[cells], load[cells]-settled)
        flow += np.log1p(area)
        wear += cut
        h = relax(bed.reshape(n, n), limit, (.1+.12*s["softness"]/100)*min(1, strength*3), 1+s["softness"]//34)
    return h, flow/steps, wear, laid


def relax(h, limit, rate, steps):
    """Material on slopes steeper than ``limit`` per cell slides to the lower side; the total does not change."""
    for _ in range(steps):
        delta = np.zeros_like(h)
        for a, b in ((np.s_[:-1], np.s_[1:]), (np.s_[:, :-1], np.s_[:, 1:])):
            d = h[a]-h[b]
            move = np.sign(d)*np.maximum(np.abs(d)-limit, 0)*rate
            delta[a] -= move
            delta[b] += move
        h = h+delta
    return h


def finer(field, size):
    """To a finer grid without the creases of straight interpolation."""
    from .surface import blur
    return np.array(Image.fromarray(blur(field, 1.3)).resize((size, size), Image.Resampling.BICUBIC))


def erode(field, amount, steps, s, mask, seed):
    from .terrain import resample, unit
    rng = np.random.default_rng([seed, s["variant"]])
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    source = ((field-low)/span).astype(np.float32)
    n = len(field)
    # Grids of 33, 65, 129... up to the terrain's own. "size" weighs the coarse ones, "detail" the fine ones.
    sizes = [n]
    while sizes[0] > 65:
        sizes.insert(0, (sizes[0]-1)//2+1)
    delta = np.zeros((sizes[0], sizes[0]), np.float32)
    water = None
    maps = [np.zeros((sizes[0], sizes[0]), np.float32) for _ in range(3)]
    for i, size in enumerate(sizes):
        place = i/max(1, len(sizes)-1)
        weight = (1-place)*s["size"]/60+place*s["detail"]/60
        base = resample(source, size)
        if len(delta) != size:
            delta, *maps = (finer(field, size) for field in (delta, *maps))
        h = base+delta
        # Fewer rounds on fine grids: they only have to sharpen what the coarse ones drew.
        rounds = max(1, round(steps*(1-.75*place)))
        start = np.full_like(h, 2) if water is None else np.maximum(h, resample(water, size)+.002)
        new, flow, wear, laid = carve(h, start, rounds, s, 1.4*(amount/100)**1.5*weight*(1-.45*place), rng)
        if mask is not None:
            new = h+(new-h)*resample(mask, size)
        water = new
        delta = new-base
        share = (.3, .7) if i else (0, 1)
        shape = (size, size)
        maps[0] = maps[0]*share[0]+unit(flow.reshape(shape))*share[1]
        maps[1] += wear.reshape(shape)
        maps[2] += laid.reshape(shape)
    height = low+(source+delta)*span
    flow, wear, laid = maps
    return height.astype(np.float32), {"flow": unit(flow), "wear": unit(np.sqrt(np.maximum(wear, 0))),
                                       "deposits": unit(np.sqrt(np.maximum(laid, 0)))}


def snow(field, amount, steps, s, mask):
    from .terrain import resample, unit
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    n = len(field)
    east, south = np.gradient(ground, 1/(n-1))[::-1]
    steep = np.hypot(east, south)
    fall = np.clip((ground-s["line"]/100)/max(.02, s["soft"]/100*.6)+.5, 0, 1)
    if s["melt"]:
        # Slopes that face the sun lose more; "sun" is the compass direction it shines from.
        a = np.deg2rad(s["sun"])
        facing = (-east*np.sin(a)+south*np.cos(a))/np.sqrt(1+steep*steep)
        fall = fall*np.clip(1-s["melt"]/100*(.45+1.3*facing)*(1.25-ground), 0, 1)
    if s["wind"]:
        # Wind strips the side it hits and loads the sheltered one.
        a = np.deg2rad(s["windFrom"])
        lee = (east*np.sin(a)-south*np.cos(a))/np.sqrt(1+steep*steep)
        fall = fall*np.clip(1+1.6*s["wind"]/100*lee, .05, 2.2)
    if mask is not None:
        fall = fall*mask
    total = .1*(amount/100)**1.3
    hold = (.6+3.6*s["angle"]/100)/(n-1)
    # Slides start on a coarse grid, so that they can run far, and finish on the terrain's own.
    depth = fall*total
    moved = np.zeros_like(depth)
    for size in [k for k in ((n-1)//4+1, (n-1)//2+1, n) if k >= 33]:
        bed = resample(ground, size)
        pack = resample(depth, size)
        before = pack
        limit = hold*(n-1)/(size-1)
        for _ in range(max(1, round(steps*(.4+s["settle"]/70)))):
            delta = np.zeros_like(pack)
            top = bed+pack
            for a, b in ((np.s_[:-1], np.s_[1:]), (np.s_[:, :-1], np.s_[:, 1:])):
                d = top[a]-top[b]
                move = np.sign(d)*np.maximum(np.abs(d)-limit, 0)*.2
                move = np.clip(move, -.24*pack[b], .24*pack[a])
                delta[a] -= move
                delta[b] += move
            pack = pack+delta
        change = resample(pack-before, n)
        depth = np.maximum(depth+change, 0)
        moved += np.abs(change)
    height = low+(ground+depth)*span
    # Snow deeper than a couple of thousandths of the range hides the ground.
    cover = np.clip(depth/(total*.22+1e-6), 0, 1)
    return height.astype(np.float32), {"snow": cover*cover*(3-2*cover), "slip": unit(moved)*cover}
