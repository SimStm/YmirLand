"""Starting terrains with real ridges and valleys: the ground rises while rivers cut it, until both nearly balance.

Stream power against uplift (Whipple and Tucker 1999), on grids of 65 to 257 samples; finer ones only add rock detail.
Every shape is a map of how fast the ground rises, so one routine makes them all."""
import numpy as np

from .erosion import drain, finer, ranks, routes, slip


def soft(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def field(n, seed, cells, octaves=4, keep=.5):
    """Smooth noise around 0, about -1 to 1, the same at every size."""
    from .surface import noise
    return (noise(n, seed, cells, octaves, keep)-.5)*3


def lines(n, seed, count, turn, wide):
    """A few long crests that bend, split and change height along the way, 0 to 1."""
    rng = np.random.default_rng([seed, 5])
    axis = np.linspace(-.5, .5, n, dtype=np.float32)
    x, y = np.meshgrid(axis, axis)
    x, y = x+.13*field(n, seed+1, 3), y+.13*field(n, seed+2, 3)
    along, across = x*np.cos(turn)+y*np.sin(turn), -x*np.sin(turn)+y*np.cos(turn)
    out = np.zeros((n, n), np.float32)
    for k in range(count):
        at = (k+.5+rng.uniform(-.25, .25))/count*1.25-.625
        lean = rng.uniform(-.35, .35)
        far = np.abs(across-at-lean*along)*count
        tall = .62+.38*np.sin(along*rng.uniform(4, 9)+rng.uniform(0, 6))
        out = np.maximum(out, np.exp(-(far/wide)**1.4)*tall)
    return out


def uplift(op, amount, n, seed):
    """How fast the ground rises (0 to 1), and the level water leaves at."""
    t = amount/100
    rng = np.random.default_rng([seed, len(op)])
    axis = np.linspace(-1, 1, n, dtype=np.float32)
    x, y = np.meshgrid(axis, axis)
    bend = field(n, seed+11, 3)
    if op == "ridges":
        up = lines(n, seed, 2+int(amount % 4), rng.uniform(0, np.pi), .62)
        return .05+.95*np.clip(up+.12*bend, 0, 1)
    if op == "mountain":
        turn = rng.uniform(0, np.pi)
        u = x+.22*bend
        v = y+.22*field(n, seed+12, 3)
        a, b = u*np.cos(turn)+v*np.sin(turn), -u*np.sin(turn)+v*np.cos(turn)
        far = np.sqrt((a*.75)**2+(b*1.25)**2)
        wide = .95-.45*t  # a low amount spreads the massif, as in the classic shape
        return soft(1.15-far/wide)**.8*(.75+.25*np.clip(1-np.abs(b*3), 0, 1))+.015
    if op == "islands":
        land = field(n, seed+13, 3+int(4*t), 4, .5)+.55-1.1*t-1.1*np.clip(np.hypot(x, y)-.5, 0, 1)
        return np.clip(land*1.5, 0, 1)**.7
    if op == "volcano":
        return .02+.1*soft(1-np.hypot(x, y))
    return np.full((n, n), .06, np.float32)+.03*np.clip(bend, -1, 1)


def first(op, amount, n, seed):
    """Ground to begin with, and the cells water always leaves at (sea, or the river of a canyon)."""
    t = amount/100
    axis = np.linspace(-1, 1, n, dtype=np.float32)
    x, y = np.meshgrid(axis, axis)
    bend = field(n, seed+11, 3)
    if op == "volcano":
        far = np.hypot(x+.05*bend, y+.05*field(n, seed+12, 3))
        return np.exp(-far*3.1)*1.15*(1+.06*bend), None
    if op == "canyon":
        rng = np.random.default_rng([seed, 9])
        turn = rng.uniform(-.5, .5)
        a, b = x*np.cos(turn)+y*np.sin(turn), -x*np.sin(turn)+y*np.cos(turn)
        path = .3*np.sin(a*rng.uniform(2.5, 4)+rng.uniform(0, 6))+.14*np.sin(a*rng.uniform(7, 10))+.16*field(n, seed+14, 5)
        far = np.abs(b-path)
        return .9+.1*bend+.12*np.abs(b), far < max(.012, 1.6/n)+.05*t
    return uplift(op, amount, n, seed)*.02, uplift(op, amount, n, seed) <= 0 if op == "islands" else None


# How long the rivers work, how strongly, and the steepest slope the ground holds.
WORK = {"mountain": (30, 1, 4), "ridges": (30, 1, 4), "volcano": (8, .5, 4), "canyon": (6, .45, 9), "islands": (26, .8, 4)}

# Share of the smooth body of the massif in the final height.
BODY = {"mountain": .5, "ridges": .5, "volcano": .15, "canyon": .1, "islands": .5}


def grow(op, amount, size, seed):
    seed += amount if op == "ridges" else 0
    rng = np.random.default_rng([seed, 3])
    rounds, power, hold = WORK[op]
    sizes = [size]
    while sizes[0] > 65:
        sizes.insert(0, (sizes[0]-1)//2+1)
    h = None
    for i, n in enumerate(k for k in sizes if k <= 257 or k == sizes[0]):
        rise = .09*uplift(op, amount, n, seed)
        ground, out = first(op, amount, n, seed)
        rough = .003*rng.random((n, n), np.float32)
        h = ground+rough if h is None else finer(h, n)+rough*.5
        full = np.full_like(h, 9)
        for step in range(max(3, round(rounds*.5**i))):
            if out is not None:
                h[out] = full[out] = 0
            w = drain(h, full, 3*n if step == 0 else 12)
            full = w+rise
            target, length = routes(w, rng, 5)
            if out is not None:
                stay = np.flatnonzero(out)
                target[stay] = stay
            levels = ranks(target)
            now = np.ones(n*n, np.float32)
            for cells in levels[:0:-1]:
                np.add.at(now, target[cells], now[cells])
            area = now if step == 0 else area*.5+now*.5
            bed = (h+rise).ravel()
            edge = levels[0]
            bed[edge] = h.ravel()[edge]
            # Water gathers over a hillside before it digs: valleys keep some distance from each other.
            gain = .63*power*np.maximum(area/(n*n)-.00006, 0)**.47*(n-1)/length
            for cells in levels[1:]:
                low = np.minimum(bed[target[cells]], bed[cells])
                bed[cells] = (bed[cells]+gain[cells]*low)/(1+gain[cells])
            h = slip(bed.reshape(n, n), hold, 6)
    return np.maximum(h, 0)


def landform(op, amount, size, seed, relief, roughness):
    from .surface import blur
    from .terrain import resample, unit
    h = grow(op, amount, size, seed)
    while len(h) < size:
        h = slip(finer(h, min(size, 2*len(h)-1)), WORK[op][2], 6)
    h = unit(h if len(h) == size else resample(h, size))
    # The whole massif carries its valleys: floors climb towards the middle, and slopes stay walkable.
    share = BODY[op]
    h = h*(1-share)+blur(h, .05*size)*share
    if op == "islands":
        h = np.maximum(h-float(np.quantile(h, .02))-.02, 0)
    h = unit(h)
    if op == "volcano":
        axis = np.linspace(-1, 1, size, dtype=np.float32)
        x, y = np.meshgrid(axis, axis)
        far = np.hypot(x, y)+.012*field(size, seed+21, 9)
        wide = .05+.2*amount/100
        rim = float(np.median(h[np.abs(far-wide) < .02]))
        inside = rim*(.62+.38*soft(far/wide)**1.5)
        h = unit(np.where(far < wide*1.15, np.minimum(h, np.maximum(inside, 0)), h))
    if op == "canyon":
        from .rock import beds
        layers = beds(h+.03*field(size, seed+22, 4), .11, .8, np.random.default_rng([seed, 4]))
        h = unit(h*.45+(layers-.03*field(size, seed+22, 4))*.55)
    # Rock detail lives on slopes; plains stay clean.
    south, east = np.gradient(blur(h, 3*size/1025), 1/(size-1))
    steep = np.clip(np.hypot(south, east)/5, 0, 1.4)
    detail = field(size, seed+31, 24, 7, .38+.0025*roughness)
    crest = 1-np.abs(field(size, seed+32, 40, 6, .38+.0025*roughness))
    return (unit(h+steep*(.006*detail+.005*crest)*roughness/60)*relief).astype(np.float32)
