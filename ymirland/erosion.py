"""River erosion over a pyramid of grids, and snow that settles, slides, drifts and melts.

Heights are worked on as a fraction of their own range over a square of side 1, so a result does not depend on units.
The same seed gives the same result. Both functions return the new height and the maps they leave (0 to 1).
"""
import numpy as np
from PIL import Image

from . import gpu

CREEP = .7
STEEP = 1.5, 1.6
# Rivers are drawn on grids up to this side. A larger terrain takes its valleys from here and adds its own fine relief.
RIVERS = 4097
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


def mixed(v):
    v = (v ^ (v >> np.uint32(16)))*np.uint32(0x7feb352d)
    v = (v ^ (v >> np.uint32(15)))*np.uint32(0x846ca68b)
    return v ^ (v >> np.uint32(16))


def luck(n, step, seed):
    """One draw per cell for each neighbour, made from the cell's place: the graphics card makes the same ones."""
    with np.errstate(over="ignore"):
        cell = mixed(np.arange(n*n, dtype=np.uint32) ^ np.uint32((step+1)*0x9e3779b9 & 0xffffffff))
        for k in range(8):
            r = mixed(cell+np.uint32((k*0x85ebca6b+seed) & 0xffffffff))
            yield np.log(-np.log(((r >> np.uint32(8)).astype(np.float32)+.5)/16777216)).reshape(n, n)


def routes(w, rng, follow=5, step=0):
    """One receiver per cell, chosen among the lower neighbours with a chance that grows with the slope.

    A fixed steepest neighbour draws straight lines along the grid; a weighted draw, repeated, does not."""
    n = len(w)
    index = np.arange(n*n, dtype=np.int32).reshape(n, n)
    best = np.full((n, n), -np.inf, np.float32)
    target = index.copy()
    length = np.ones((n, n), np.float32)
    dice = luck(n, step, int(rng.integers(2**32))) if n > 2049 else None
    for dy, dx in NEIGHBOURS:
        far = (dy*dy+dx*dx)**.5
        slope = (w-shift(w, dy, dx, np.inf))/far
        with np.errstate(divide="ignore", invalid="ignore"):
            draw = next(dice) if dice else np.log(np.maximum(rng.standard_exponential(w.shape, np.float32), 1e-38))
            chance = np.where(slope > 0, follow*np.log(slope)-draw, -np.inf)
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
    done = gpu.attempt(n, lambda c: c.carve(h, start, steps, s, strength, rng, force.reshape(n, n), power, limit, spring), 4, rng)
    if done:
        return done
    for step in range(steps):
        w = drain(h, start, 24 if step == 0 else 6)
        start = w
        target, length = routes(w, rng, 2.5 if n < 200 else 4, step)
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


def incise(h, start, steps, k, limit, rate, rng):
    """One grid of the "valleys" style: rivers cut in proportion to water and slope, and what they carry settles where
    the ground flattens (stream power with deposition, as in Davy and Lague 2009). Returns height and the three maps."""
    from .surface import blur
    n = len(h)
    done = gpu.attempt(n, lambda c: c.incise(h, start, steps, k, limit, rate, rng), 4, rng)
    if done:
        return done
    count = n*n
    flow, wear, laid = (np.zeros(count, np.float32) for _ in range(3))
    area = None
    for step in range(steps):
        w = drain(h, start, 30 if step == 0 else 8)
        start = w
        target, length = routes(w, rng, 5, step)
        levels = ranks(target)
        now = np.ones(count, np.float32)
        for cells in levels[:0:-1]:
            np.add.at(now, target[cells], now[cells])
        # Water of the last rounds counts too: valleys keep their place while the draw of the routes changes.
        area = now if area is None else area*.6+now*.4
        old = h.ravel()
        bed = old.copy()
        slope = np.maximum(old-old[target], 0)*(n-1)/length
        gain = k["cut"]/steps*(area/count)**.337*(n-1)/length*np.clip((slope+.05)/2, .02, 4)**.305
        for cells in levels[1:]:
            low = np.minimum(bed[target[cells]], bed[cells])
            bed[cells] = (bed[cells]+gain[cells]*low)/(1+gain[cells])
        cut = old-bed
        load = cut+k["feed"]/steps
        rest = np.zeros(count, np.float32)
        slope = np.maximum(bed-bed[target], 0)*(n-1)/length
        share = np.minimum(k["settle"]/np.maximum(now, 1)/(1+.135*slope), .9)
        room = np.maximum(w.ravel()-old, 0)
        for cells in levels[:0:-1]:
            down = np.maximum(load[cells]*share[cells], np.minimum(load[cells], room[cells]*.5))
            rest[cells] = down
            np.add.at(load, target[cells], load[cells]-down)
        rest = rest.reshape(n, n)
        rest[0], rest[-1] = rest[1], rest[-2]
        rest[:, 0], rest[:, -1] = rest[:, 1], rest[:, -2]
        rest = blur(rest, 2)
        h = relax(bed.reshape(n, n)+rest, limit/(n-1), rate, 2)
        flow += np.log1p(now)
        wear += cut
        laid += rest.ravel()
    return h, flow/steps, wear, laid


def finer(field, size):
    """To a finer grid without the creases of straight interpolation."""
    from .surface import blur
    return np.array(Image.fromarray(blur(field, 1.3)).resize((size, size), Image.Resampling.BICUBIC))


def settle(ground, loose, hold, rounds, coarsest=65):
    """Loose material slides over firm ground until its surface is no steeper than ``hold``; the ground stays.

    The slope is taken in its own direction, not per axis: a limit per axis draws lines along the grid. Coarse grids go
    first, so that material can travel far in few rounds."""
    n = len(ground)
    sizes = [n]
    while sizes[0] > coarsest:
        sizes.insert(0, (sizes[0]-1)//2+1)
    for i, size in enumerate(sizes):
        from .terrain import resample
        bed, pack = resample(ground, size), resample(loose, size)
        before, limit = pack, hold/(size-1)
        many = max(1, round(rounds*(1-.7*i/max(1, len(sizes)-1))))
        done = gpu.attempt(size, lambda c: c.slump(bed, pack, limit, many, .22))
        if done is not None:
            pack, many = done, 0
        for _ in range(many):
            south, east = np.gradient(bed+pack)
            top, delta = bed+pack, np.zeros_like(pack)
            for a, b, across in ((np.s_[:-1], np.s_[1:], east), (np.s_[:, :-1], np.s_[:, 1:], south)):
                d = top[a]-top[b]
                steep = np.sqrt(d*d+((across[a]+across[b])/2)**2)+1e-12
                move = np.clip(d*np.maximum(1-limit/steep, 0)*.22, -.24*pack[b], .24*pack[a])
                delta[a] -= move
                delta[b] += move
            pack = pack+delta
        loose = pack if size == n else np.maximum(loose+finer(pack-before, n), 0)
    return loose


def scree(field, amount, steps, angle, mask):
    """Rock steeper than the angle of repose crumbles, and the debris rests below it as even slopes."""
    from .surface import blur
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    hold = 1.5+.07*angle
    south, east = np.gradient(blur(ground, 2), 1/(len(ground)-1))
    loose = .05*amount/100*np.clip(np.hypot(south, east)/hold-1, 0, 1.5)
    if mask is not None:
        loose = loose*mask
    loose = loose.astype(np.float32)
    return (low+(ground-loose+settle(ground-loose, loose, hold, 5*steps))*span).astype(np.float32)


def slip(h, limit, rounds):
    """Whatever stands steeper than ``limit`` (over a side of 1) moves downhill, rock included; the total is kept."""
    limit = limit/(len(h)-1)
    done = gpu.attempt(len(h), lambda c: c.slip(h, limit, rounds))
    if done is not None:
        return done
    for _ in range(rounds):
        south, east = np.gradient(h)
        delta = np.zeros_like(h)
        for a, b, across in ((np.s_[:-1], np.s_[1:], east), (np.s_[:, :-1], np.s_[:, 1:], south)):
            d = h[a]-h[b]
            steep = np.sqrt(d*d+((across[a]+across[b])/2)**2)+1e-12
            move = d*np.maximum(1-limit/steep, 0)*.22
            delta[a] -= move
            delta[b] += move
        h = h+delta
    return h


def repose(field, amount, steps, angle, mask):
    """Slopes give way until they rest at one angle, and fine debris fills the creases below them.

    Numbers fitted to five measured cases."""
    from .surface import blur
    from .terrain import resample
    if not amount:
        return field.astype(np.float32)
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    n, strength, hold = len(field), amount/100, .94*(1.5+.07*angle)
    sizes = [n]
    while sizes[0] > 65:
        sizes.insert(0, (sizes[0]-1)//2+1)
    delta = np.zeros((sizes[0], sizes[0]), np.float32)
    for size in sizes:
        base = resample(ground, size)
        if len(delta) != size:
            delta = finer(delta, size)
        # Coarse grids move material far for little work, so they get most of the rounds.
        rounds = 17*strength*(steps/2)**.43*2.7**np.log2(512/(size-1))
        delta = slip(base+delta, hold, int(np.clip(round(rounds), 1, 300)))-base
    h = ground+delta
    for reach, share in ((1, 1), (2, 1), (4, 1), (8, .2)):
        h = h+np.maximum(blur(h, reach*n/1025)-h, 0)*.48*strength**.3*share
    change = h-ground
    return (field+(change if mask is None else change*mask)*span).astype(np.float32)


def erode(field, amount, steps, s, mask, seed, tall=.25):
    """``tall`` is the height range over the ground width, both in metres."""
    from .terrain import resample, unit
    rng = np.random.default_rng([seed, s["variant"]])
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    source = ((field-low)/span).astype(np.float32)
    n = len(field)
    open_valleys = s["style"] == "valleys"
    if open_valleys and not amount:
        return field.astype(np.float32), {k: np.zeros((n, n), np.float32) for k in ("flow", "wear", "deposits")}
    # Grids of 33, 65, 129... up to the terrain's own. "size" weighs the coarse ones, "detail" the fine ones.
    sizes = [min(n, RIVERS)]
    while sizes[0] > 65:
        sizes.insert(0, (sizes[0]-1)//2+1)
    delta = np.zeros((sizes[0], sizes[0]), np.float32)
    water = None
    if open_valleys:
        # Numbers fitted to eleven measured cases.
        time = 20*(amount/100)**2.5
        dig = .082*time**.67*(.34+.66*s["downcut"]/25)
        wide = 10**(s["size"]/30-2.7)  # width of the main valleys over the terrain's width: 0.2 at 60
        bank = 1.948*(1+.006*s["downcut"])*(.4+.6*s["angle"]/45)
        # Real slopes have a limit in degrees: on terrain that is tall for its width, banks give way sooner and creep more.
        over = max(0, min(tall, 1.5)/.25-1)
        bank /= 1+STEEP[0]*over
        soft = 1+STEEP[1]*over
    maps = [np.zeros((sizes[0], sizes[0]), np.float32) for _ in range(3)]
    for i, size in enumerate(sizes):
        place = i/max(1, len(sizes)-1)
        weight = (1-place)*s["size"]/60+place*s["detail"]/60
        if open_valleys:
            octave = np.log2(8/(size-1)/wide)  # above 0, this grid draws valleys wider than wanted
            weight = .449**octave if octave > 0 else (
                .98**-octave*(.25+.005*s["detail"])**max(0, min(-octave, np.log2((size-1)/256))))
            if weight < .02 and i < len(sizes)-1:
                continue
        base = resample(source, size)
        if len(delta) != size:
            delta, *maps = (finer(field, size) for field in (delta, *maps))
        h = base+delta
        # Fewer rounds on fine grids: they only have to sharpen what the coarse ones drew.
        rounds = max(2, round(steps*(.67-.4*place))) if open_valleys else max(1, round(steps*(1-.75*place)))
        start = np.full_like(h, 2) if water is None else np.maximum(h, resample(water, size)+.002)
        if open_valleys:
            settling = s["deposit"]/40
            new, flow, wear, laid = incise(h, start, rounds, {
                "cut": dig*weight, "settle": 1.453*settling,
                "feed": .006*settling*time**.277*weight**2*min(1, wide/.1)}, bank,
                (.08+.003*s["softness"])*min(1, weight), rng)
        else:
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
    if len(delta) != n:
        delta, *maps = (finer(field, n) for field in (delta, *maps))
    flow, wear, laid = maps
    if open_valleys:
        # Hillsides creep: the longer the rivers work, the softer the finest relief between them.
        from .surface import blur
        ground = source+delta
        creep = min(.7, CREEP*(time/20)**.7*soft)*(s["softness"]/40)
        change = (blur(ground, 1.3*n/1025)-ground)*creep
        delta = delta+(change if mask is None else change*mask)
    if s["fill"]:
        # Part of what the rivers wore away spreads over the valley floors as nearly level ground.
        ground = source+delta
        sediment = .05*(s["fill"]/100)**1.6*unit(np.sqrt(np.maximum(wear, 0)))
        if mask is not None:
            sediment = sediment*mask
        ground = ground-.3*sediment
        rest = settle(ground, sediment.astype(np.float32), .5, 60, 33)
        delta = ground+rest-source
        laid = laid+rest
    height = low+(source+delta)*span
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
    total = .1*(amount/100)**1.3*(1+2*s["deep"]/100)
    hold = (.6+3.6*s["angle"]/100)/(n-1)
    # Slides start on a coarse grid, so that they can run far, and finish on the terrain's own.
    depth = fall*total
    moved = np.zeros_like(depth)
    for size in [k for k in ((n-1)//4+1, (n-1)//2+1, n) if k >= 33]:
        bed = resample(ground, size)
        pack = resample(depth, size)
        before = pack
        limit = hold*(n-1)/(size-1)
        many = max(1, round(steps*(.4+s["settle"]/70)))
        done = gpu.attempt(size, lambda c: c.slump(bed, pack, limit, many, .2, own=False))
        if done is not None:
            pack, many = done, 0
        for _ in range(many):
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
    if s["bury"]:
        # A deep pack hides the relief below it: its surface is smooth where it is thick, and follows the rock where thin.
        from .surface import blur
        pack = float(depth.mean())
        for reach in (1, 2, 4, 8, 16):
            top = blur(ground+depth, max(.5, reach*n/1025))
            full = np.clip(depth/max(.006*reach, 1e-6), 0, 1)*s["bury"]/100
            depth = np.maximum(depth+(top-ground-depth)*full, 0)
        depth *= pack/max(float(depth.mean()), 1e-9)
    height = low+(ground+depth)*span
    # Snow deeper than a couple of thousandths of the range hides the ground.
    cover = np.clip(depth/(total*.22+1e-6), 0, 1)
    return height.astype(np.float32), {"snow": cover*cover*(3-2*cover), "slip": unit(moved)*cover}
