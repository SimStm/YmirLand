"""Rock as it shows at the surface: layers of different hardness, broken slabs, joints and valleys widened by ice.

Heights are fractions of the terrain's own range over a square of side 1, as in ``erosion.py``."""
import numpy as np

from .node_settings import settings


def plane(size):
    grid = np.linspace(-.5, .5, size, dtype=np.float32)
    return np.meshgrid(grid, grid)  # x to the east, y to the south


def heading(degrees):
    """Unit vector (east, south) of a compass direction."""
    a = np.deg2rad(degrees)
    return float(np.sin(a)), float(-np.cos(a))


def gradient(size, s):
    """0 to 1: a ramp that rises towards a direction, a cone, or a dome."""
    x, y = plane(size)
    if s["shape"] == "slope":
        east, south = heading(s["towards"])
        reach = (abs(east)+abs(south))/2
        return (x*east+y*south)/(2*reach)+.5
    far = np.clip(np.hypot(x, y)*2, 0, 1)
    return 1-far if s["shape"] == "cone" else np.sqrt(1-far*far)


def beds(level, thick, hard, rng):
    """Steps of uneven thickness: ``level`` climbs slowly over a bed and fast at its edge. Close to ``level`` overall."""
    first = int(np.floor(level.min()/thick))-2
    count = int(np.ceil(level.max()/thick))+3-first
    edges = (first+np.arange(count)+rng.uniform(-.35, .35, count))*thick
    power = 1+hard*rng.uniform(2, 9, count)  # each bed resists in its own way
    k = np.clip(np.searchsorted(edges, level, side="right")-1, 0, count-2)
    inside = (level-edges[k])/(edges[k+1]-edges[k])
    return (edges[k]+(edges[k+1]-edges[k])*np.clip(inside, 0, 1)**power[k]).astype(np.float32)


def strata(z, s, rng, seed):
    """Tilted and folded beds, thick ones first and thinner ones inside them."""
    from .surface import noise
    n = len(z)
    x, y = plane(n)
    east, south = heading(s["dip"])
    fold = (noise(n, seed+s["variant"], 3, 5, .5)-.5)*.9*s["warp"]/100
    tilt = (x*east+y*south)*s["tilt"]/45+fold
    level = z+tilt
    thick = .02+.0022*s["spacing"]
    out = level
    for share, hard in ((1, .5+s["hard"]/80), (.37, s["hard"]/100), (.14, s["hard"]/130)):
        out = beds(out, thick*share, hard, rng)
    # Beds do not show everywhere: debris covers part of them.
    seen = np.clip((noise(n, seed+s["variant"]+91, 5, 6, .6)-.5)*6+1, .15, 1)
    return z+(out-level-float(np.mean(out-level)))*seen


def sheets(z, s, seed):
    """Steeply tilted beds that cross the whole terrain, flat ground too: long lines, each bed with its own hardness, and
    a few broken bands where the pack slipped. Height to add, about -.5 to .5."""
    from .surface import noise
    n = len(z)
    x, y = plane(n)
    seed += 31*s["variant"]
    rng = np.random.default_rng([seed, 5])
    bend = s["warp"]/100
    # Distance across the beds, in widths of the terrain. The steeper they stand, the less the relief bends their lines.
    follow = .55*(1-min(s["tilt"], 60)/70)
    east, south = heading(s["dip"])
    run = (x*east+y*south+z*follow+(noise(n, seed+1, 3, 3, .4)-.5)*.75*bend
           + (noise(n, seed+2, 14, 5, .6)-.5)*(.012+.03*bend))
    broken = np.zeros_like(z)
    slip = np.zeros_like(z)
    for k in range(3):
        a = np.deg2rad(s["dip"]+rng.choice((-1, 1))*rng.uniform(35, 65))
        line = (x*np.sin(a)-y*np.cos(a)+(noise(n, seed+40+k, 3, 6, .55)-.5)*.3-rng.uniform(-.38, .38))
        side = np.clip(line/max(.012, 3/n)+.5, 0, 1)
        run = run+side*rng.uniform(-.06, .06)
        slip += side*rng.uniform(.4, 1)*rng.choice((-1, 1))
        broken = np.maximum(broken, np.clip(1-np.abs(line)/.03, 0, 1)*rng.uniform(.5, 1))
    out, total = np.zeros_like(z), 0
    thick = .04+.0026*s["spacing"]
    for k, share in enumerate((1, .45, .2, .09, .04)):
        size = thick*share
        if size*(n-1) < 3:  # thinner than the grid can draw
            break
        first = int(np.floor(run.min()/size))-2
        count = int(np.ceil(run.max()/size))+3-first
        edges = (first+np.arange(count)+rng.uniform(-.4, .4, count))*size
        tall = rng.uniform(.15, 1, count)**(.4+s["hard"]/60)  # hard beds stand out, soft ones are worn down
        i = np.clip(np.searchsorted(edges, run, side="right")-1, 0, count-2)
        inside = (run-edges[i])/(edges[i+1]-edges[i])
        # A bed rises gently along the dip and breaks off in a short face.
        face = max(.12, 2.2/(size*(n-1)))
        shape = np.minimum(inside/(1-face), np.clip((1-inside)/face, 0, 1))
        worn = np.clip((noise(n, seed+60+k, 4+4*k, 5, .6)-.5)*3+.75, .2, 1)
        out = out+share**.75*(tall[i]*shape*worn).astype(np.float32)
        total += share**.75
    out = out/total*(1+.8*broken)-.35*broken*noise(n, seed+90, 24, 6, .7)+slip*.12
    return (out-float(out.mean())).astype(np.float32)


def slabs(z, s, rng, seed):
    """Angular blocks that lean the same way and break through the ground on slopes. Height to add, 0 to 1."""
    from .surface import blur, noise
    n = len(z)
    x, y = plane(n)
    turn = np.deg2rad(s["dip"])
    south, east = np.gradient(blur(z, max(1, n/200)), 1/(n-1))
    steep = np.hypot(south, east)
    show = np.clip(steep/max(float(np.percentile(steep, 90)), 1e-6)*1.6-.35, 0, 1)
    patch = noise(n, seed+31*s["variant"]+7, 9, 4, .55)
    show = show*np.clip((patch-np.quantile(patch, 1-min(1, .25+s["density"]/80)))*14, 0, 1)
    out = np.zeros_like(z)
    for layer, share in enumerate((1, .55, .3)):
        cell = (.012+.0007*s["block"])*share
        count = int(np.ceil(1/cell))+3
        spot = rng.uniform(.15, .85, (count, count, 2)).astype(np.float32)
        angle = (turn+rng.normal(0, .3, (count, count))).astype(np.float32)
        long = rng.uniform(.4, .75, (count, count)).astype(np.float32)
        tall = rng.uniform(.35, 1, (count, count)).astype(np.float32)*share
        tall *= rng.random((count, count)) < .15+.7*s["density"]/100  # many places stay empty
        gx, gy = (x+.5)/cell+1, (y+.5)/cell+1
        i, j = gx.astype(np.int32), gy.astype(np.int32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                a, b = np.clip(j+dj, 0, count-1), np.clip(i+di, 0, count-1)
                px, py = gx-(b+spot[a, b, 0]), gy-(a+spot[a, b, 1])
                c, q = np.cos(angle[a, b]), np.sin(angle[a, b])
                along, across = px*c+py*q, -px*q+py*c
                # A box cut by its corners, with a top that leans across the strike.
                edge = 1-np.maximum.reduce([np.abs(along)/long[a, b], np.abs(across)/(.5*long[a, b]),
                                            (np.abs(along)+1.4*np.abs(across))/(1.25*long[a, b])])
                top = np.clip(.5+across/long[a, b], 0, 1)*tall[a, b]
                out = np.maximum(out, np.clip(edge*5, 0, 1)*top)
    if not s["cover"]:
        return out*show
    return out*show*(1-s["cover"]/100)+ledges(z, s, seed)*s["cover"]/100


def ledges(z, s, seed):
    """A whole surface of leaning plates: each rises gently along the dip and ends in a broken face. 0 to 1."""
    from .surface import noise
    n = len(z)
    x, y = plane(n)
    east, south = heading(s["dip"])
    seed += 31*s["variant"]
    out = np.zeros_like(z)
    total = 0
    for k, share in enumerate((1, .42, .17, .07)):
        size = (.05+.0025*s["block"])*share
        cells = max(3, round(.55/size))
        bend = (noise(n, seed+3*k, min(cells, n//4), 6, .47)-.5)*3.2
        # Faces follow the ground a little, so that they climb hillsides instead of crossing them.
        run = (x*east+y*south+.35*z)/size+bend
        plate = np.floor(run)
        inside = run-plate
        tall = np.clip((noise(n, seed+3*k+1, min(cells, n//4), 3, .5)-.5)*4+.3+.7*s["density"]/100, .05, 1)
        out += share*tall*inside*np.clip((1-inside)*9, 0, 1)
        total += share
    return out/total


def joints(size, s, rng, seed, blocks=False):
    """Depth of a net of cracks, 0 to 1: long ones, and shorter ones between them. With ``blocks``, also how each piece
    of rock between the cracks sank and leaned, -1 to 1."""
    from .surface import noise
    n = size
    x, y = plane(n)
    bend = [(noise(n, seed+s["variant"]*7+k, 7, 5, .55)-.5)*.16*s["warp"]/100 for k in (1, 2)]
    out = np.zeros((n, n), np.float32)
    moved = np.zeros((n, n), np.float32)
    for share, depth in ((1, 1), (2.7, .45)):
        count = max(2, round(s["cells"]*share))
        spot = rng.uniform(.08, .92, (count+4, count+4, 2)).astype(np.float32)
        gx = np.clip((x+bend[0]+.5)*count+2, 1, count+2.999)
        gy = np.clip((y+bend[1]+.5)*count+2, 1, count+2.999)
        i, j = gx.astype(np.int32), gy.astype(np.int32)
        near = np.full((n, n), np.inf, np.float32)
        second = near.copy()
        if blocks:
            drop, lean_x, lean_y = (np.random.default_rng([seed, s["variant"], count, 9]).uniform(-1, 1, (3, count+4, count+4))
                                    .astype(np.float32))
            piece = np.zeros((n, n), np.float32)
        for dj in (-1, 0, 1):
            for di in (-1, 0, 1):
                p = spot[j+dj, i+di]
                px, py = gx-(i+di+p[..., 0]), gy-(j+dj+p[..., 1])
                d = np.hypot(px, py)
                if blocks:
                    k = j+dj, i+di
                    piece = np.where(d < near, .55*drop[k]+.6*(lean_x[k]*px+lean_y[k]*py), piece)
                second = np.where(d < near, near, np.minimum(second, d))
                near = np.minimum(near, d)
        # Never thinner than two cells, or the line breaks up.
        wide = max(.02+.0035*s["width"], 2.5*count/(n-1))
        # Cracks open in some places and close in others, so that no closed honeycomb is left.
        open_ = np.clip((noise(n, seed+s["variant"]*7+count, max(3, count//2), 3, .5)-.5)*5+.55, 0, 1)
        out = np.maximum(out, depth*open_*np.clip(1-(second-near)/(wide*(.4+.6*open_)), 0, 1)**.8)
        if blocks:
            moved += piece/share
    return (out, moved) if blocks else out


def sheet(z, s, steps):
    """A wide pack of ice: all low ground sinks, broadly, and only the ridges above the ice keep their height."""
    from .erosion import settle
    from .surface import blur
    deep = .02+.0036*s["load"]
    thick = blur(settle(z, np.full_like(z, deep), .1+.016*s["firm"], round(12.5*steps), 33), len(z)/400)
    return np.clip(thick/max(float(np.percentile(thick, 99.5)), 1e-6), 0, 1)**min(1, .33+3.4*deep)


def ice(z, s, steps):
    """How deep ice digs, 0 to 1. Ice lies in the valleys until its surface is nearly level, and the thickest digs most:
    a V becomes a U."""
    from .erosion import settle
    from .surface import blur
    n = len(z)
    snow = np.clip((z-s["line"]/100)/.12+.5, 0, 1)*(.02+.0009*s["load"])
    thick = settle(z, snow.astype(np.float32), .35+.02*s["firm"], 8*steps, 33)
    thick = blur(thick, max(1, n/160))
    deep = np.clip(thick/max(float(np.percentile(thick, 97)), 1e-6), 0, 1)
    return deep*deep*(3-2*deep)


def apply(node, a, mask, size, relief, seed):
    s, op, t = settings(node), node["op"], node["amount"]/100
    if op == "gradientYL":
        return (gradient(size, s)*t*relief).astype(np.float32)
    rng = np.random.default_rng([seed, s.get("variant", 0), len(op)])
    low, span = float(a.min()), max(float(np.ptp(a)), 1e-6)
    z = ((a-low)/span).astype(np.float32)
    if op == "bedsYL":
        # "depth" goes past the natural size of a step: at 100 the layers reshape the terrain.
        change = (sheets(z, s, seed)*.1 if s["style"] == "sheets" else strata(z, s, rng, seed)-z)*t*(1+.05*s["depth"])
    elif op == "slabsYL":
        change = slabs(z, s, rng, seed)*(.03+.0012*s["block"])*(1+2*s["cover"]/100)*t
    elif op == "jointsYL":
        cracks, moved = joints(size, s, rng, seed, True) if s["shift"] else (joints(size, s, rng, seed), 0)
        change = -cracks*.12*t+moved*s["shift"]/s["cells"]*.012*t
    else:
        steps = node.get("iterations", 12)
        change = -sheet(z, s, steps)*.6*t if s["style"] == "sheet" else -ice(z, s, steps)*.3*t
    if mask is not None:
        change = change*mask
    return (a+change*span).astype(np.float32)
