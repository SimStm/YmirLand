"""Colour from satellite ramps, layers of texture, weathering and colour carried by water; and the range mask.

Textures are sRGB floats from 0 to 1, as in the older colour nodes."""
import numpy as np
from PIL import Image

from .node_settings import settings


def noise(size, seed, cells=6, octaves=7, keep=.55):
    """Smooth random field from 0 to 1, down to details of two samples."""
    rng = np.random.default_rng(seed)
    total, weight, out = 0., 1., np.zeros((size, size), np.float32)
    for _ in range(octaves):
        if cells >= size:
            break
        grid = Image.fromarray(rng.random((cells+1, cells+1), np.float32))
        out += np.asarray(grid.resize((size, size), Image.Resampling.BICUBIC))*weight
        total += weight
        weight *= keep
        cells *= 2
    return np.clip(out/total, 0, 1)


def blur(field, radius):
    """Gaussian blur of a height or a mask, through half-size copies for a wide radius."""
    n = len(field)
    small = max(9, min(n, round(n/max(1, radius/2))))
    image = Image.fromarray(field.astype(np.float32))
    if small < n:
        image = image.resize((small, small), Image.Resampling.BOX)
    pixels = np.asarray(image)
    kernel = np.exp(-.5*(np.arange(-4, 5)/min(2, radius*small/n))**2)
    kernel /= kernel.sum()
    pad = np.pad(pixels, 4, mode="edge")
    pad = sum(k*pad[i:i+small] for i, k in enumerate(kernel))
    pad = sum(k*pad[:, i:i+small] for i, k in enumerate(kernel))
    return np.asarray(Image.fromarray(pad.astype(np.float32)).resize((n, n), Image.Resampling.BICUBIC))


def steepness(z):
    """0 on flat ground, 1 at a drop of the whole range over about a sixth of the width; from ``z`` in 0 to 1."""
    dy, dx = np.gradient(z, 1/(len(z)-1))
    slope = np.hypot(dx, dy)
    return slope/(slope+2)


def cavity(z):
    """Hollows near 0, ridges near 1, flat ground at one half; two sizes of detail."""
    n = len(z)
    d = (z-blur(z, max(2, n*.008)))+.5*(z-blur(z, max(4, n*.03)))
    return np.clip(.5+d/(4*float(d.std())+1e-6), 0, 1)


def wetness(a):
    from .memo import remember
    return remember("wetness", drained, a)


def drained(a):
    from .erosion import drain, ranks, routes
    n = len(a)
    z = (a-a.min())/max(float(np.ptp(a)), 1e-6)
    rng = np.random.default_rng(7)
    flow = np.zeros(n*n, np.float32)
    w = drain(z.astype(np.float32), np.full_like(z, 2, np.float32) if n <= 129 else z+.01, 40)
    for _ in range(3):
        target, _ = routes(w, rng)
        area = np.ones(n*n, np.float32)
        for cells in ranks(target)[:0:-1]:
            np.add.at(area, target[cells], area[cells])
        flow += np.log1p(area)
    flow = blur(flow.reshape(n, n), 2)
    return (flow-flow.min())/max(float(np.ptp(flow)), 1e-6)


def band(value, low, high, soft):
    """1 between ``low`` and ``high``, with soft edges. An end at 0 or 1 does not cut."""
    width = max(.004, soft*.5)
    out = np.ones_like(value)
    if low > 0:
        out *= np.clip((value-low)/width+.5, 0, 1)
    if high < 1:
        out *= np.clip((high-value)/width+.5, 0, 1)
    return out*out*(3-2*out)


def selection(z, s, breakup, seed, cells=9):
    ragged = 0 if not breakup else (noise(len(z), seed, cells)-.5)*breakup
    pick = {k: s[k]/100 for k in ("altLow", "altHigh", "slopeLow", "slopeHigh", "soft")}
    return (band(np.clip(z+ragged*.35, 0, 1), pick["altLow"], pick["altHigh"], pick["soft"])
            * band(np.clip(steepness(z)+ragged*.35, 0, 1), pick["slopeLow"], pick["slopeHigh"], pick["soft"]))


def adjust(rgb, hue, saturation, light):
    """Hue turned round the grey axis, saturation and lightness, each from -1 to 1."""
    if hue:
        angle = hue*np.pi
        c, k = np.cos(angle), np.sin(angle)
        one = (1-c)/3
        r = k/3**.5
        turn = np.array([[c+one, one-r, one+r], [one+r, c+one, one-r], [one-r, one+r, c+one]], np.float32)
        rgb = rgb @ turn.T
    if saturation:
        grey = (rgb @ np.array([.2126, .7152, .0722], np.float32))[..., None]
        rgb = grey+(rgb-grey)*(1+saturation)
    if light:
        rgb = rgb*(1+light) if light < 0 else rgb+(1-rgb)*light
    return np.clip(rgb, 0, 1)


def ramp(a, mask, t, s, seed):
    from .ramps import tables
    from .terrain import unit
    z = unit(a)
    n = len(z)
    if mask is not None:
        pos = np.clip(mask, 0, 1)
    else:
        pos = {"height": lambda: z, "slope": lambda: steepness(z), "flow": lambda: wetness(a),
               "cavity": lambda: cavity(z)}[s["drive"]]()
    low, high = s["low"]/100, s["high"]/100
    pos = np.clip((pos-low)/(high-low), 0, 1) if high > low else (pos >= low).astype(np.float32)
    if t:
        # Real ground is not a clean band per altitude: broad patches, hollows and slopes move along the ramp too.
        pos = pos+t*(.55*(noise(n, seed+11, 5)-.5)+.28*(cavity(z)-.5)-.22*(steepness(z)-.3))
    if s["grain"]:
        pos = pos+s["grain"]/100*.16*(noise(n, seed+23, max(8, n//12), 4, .8)-.5)
    pos = np.clip(1-pos if s["reverse"] else pos, 0, 1)*255
    table = tables()[s["ramp"]]
    i = np.minimum(pos.astype(np.int32), 254)
    rgb = table[i]+(table[i+1]-table[i])*(pos-i)[..., None]
    return adjust(rgb.astype(np.float32), s["hue"]/100, s["saturation"]/100, s["light"]/100)


def mix(base, top, mode):
    if mode == "multiply":
        return base*top
    if mode == "screen":
        return 1-(1-base)*(1-top)
    if mode == "overlay":
        return np.where(base < .5, 2*base*top, 1-2*(1-base)*(1-top))
    if mode == "soft":
        return (1-2*top)*base*base+2*top*base
    if mode == "lighten":
        return np.maximum(base, top)
    if mode == "darken":
        return np.minimum(base, top)
    if mode == "tint":  # the colour of the top at the brightness of the base
        weights = np.array([.2126, .7152, .0722], np.float32)
        return np.clip(top*((base @ weights)/np.maximum(top @ weights, .02))[..., None], 0, 1)
    return top


def weather(rgb, a, t, s, seed):
    from .terrain import unit
    z = unit(a)
    n = len(z)
    c = cavity(z)
    patch = .55+.9*(noise(n, seed+5, 7)-.25)
    tone = s["tone"]/100
    dust = np.array([.20+.34*tone, .17+.27*tone, .14+.18*tone], np.float32)
    dirt = np.clip((.5-c)*2.4, 0, 1)*patch*s["dirt"]/100*t
    out = rgb+(dust-rgb)*np.clip(dirt, 0, .85)[..., None]
    if s["edges"]:
        worn = np.clip((c-.56)*2.6, 0, 1)*patch*s["edges"]/100*t
        out = out+(1-out)*(np.clip(worn, 0, 1)*.42)[..., None]
    if s["streaks"]:
        line = np.clip(wetness(a)*1.7-.55, 0, 1)*np.clip(steepness(z)*2.2, 0, 1)*s["streaks"]/100*t
        out = out*(1-.5*np.clip(line, 0, 1))[..., None]
    return np.clip(out, 0, 1)


def carry(rgb, a, t, s, seed):
    """Water takes colour from above and lays it along its way."""
    from .erosion import drain, ranks, routes
    from .terrain import unit
    n = len(a)
    z = unit(a).astype(np.float32)
    w = drain(z, z+.01, 40)
    rng = np.random.default_rng([seed, 3])
    keep = .8+.195*(s["reach"]/100)**.5
    total = np.zeros((n*n, 3), np.float32)
    weight = np.zeros(n*n, np.float32)
    source = rgb.reshape(-1, 3)
    slope = steepness(z).ravel()
    lift = .15+slope
    for _ in range(3):
        target, _ = routes(w, rng)
        load, water = source*lift[:, None], lift.copy()
        for cells in ranks(target)[:0:-1]:
            goal = target[cells]
            np.add.at(water, goal, water[cells]*keep)
            for k in range(3):
                np.add.at(load[:, k], goal, load[cells, k]*keep)
        total += load
        weight += water
    carried = (total/weight[:, None]).reshape(n, n, 3)
    carried = np.stack([blur(carried[..., k], 2) for k in range(3)], axis=2)
    strength = np.log1p(weight.reshape(n, n))
    strength = np.clip((strength-strength.min())/max(float(np.ptp(strength)), 1e-6)*(.6+1.6*s["streams"]/100), 0, 1)
    return np.clip(rgb+(carried-rgb)*(blur(strength.astype(np.float32), 2)*t)[..., None], 0, 1)


def apply(node, a, b, mask, extra, seed):
    from .memo import remember
    from .terrain import unit
    s = settings(node)
    t = node["amount"]/100
    op = node["op"]
    if op == "rampYL":
        return ramp(a, mask, t, s, seed)
    if op == "rangeYL":
        z = unit(a)
        out = selection(z, s, t, seed+31, 3+round((100-s["scale"])*.4))
        if s["spread"] < 180:
            south, east = np.gradient(z)
            off = np.abs((np.rad2deg(np.arctan2(-east, south))-s["facing"]+180) % 360-180)
            out = out*np.clip((s["spread"]-off)/max(2, s["soft"]*.9)+.5, 0, 1)
        return (out if mask is None else out*mask).astype(np.float32)
    if op == "layerYL":
        weight = np.full(a.shape[:2], t, np.float32)
        if extra is not None:
            weight = weight*selection(unit(extra), s, s["breakup"]/100, seed+47)
        if mask is not None:
            weight = weight*mask
        return np.clip(a+(mix(a, b, s["blend"])-a)*weight[..., None], 0, 1).astype(np.float32)
    out = weather(a, b, t, s, seed) if op == "weatherYL" else remember(op, carry, a, b, t, s, seed)
    return (out if mask is None else a+(out-a)*mask[..., None]).astype(np.float32)
