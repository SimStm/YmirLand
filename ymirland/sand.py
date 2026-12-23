"""Sand carried by a wind with a direction: dunes, drifts and the calm air behind obstacles.

Continuous model after Kroy, Sauermann and Herrmann (2002): the wind presses harder on slopes that rise towards a crest
(Jackson and Hunt), the sand in the air follows the wind with a delay, and nothing moves in the shelter behind a crest or
a rock. The delay sets the size of the dunes. The grid is turned so that the wind blows along its rows, and one cell is a
fraction of a dune, so the work does not grow with the terrain's own resolution.
"""
import numpy as np
from PIL import Image

MAPS = ("sand", "shelter", "crests")
CELLS = 32          # cells in one dune
CALM = .27          # the shelter ends where the air meets the ground again: about 15 degrees below the obstacle
SIDES = 96, 128, 160, 192, 240, 288, 320, 384, 432, 480, 512, 576  # quick for the Fourier transform
REST = .62          # tangent of the angle at which dry sand rests


def turned(field, angle, side, fill=None):
    """``field`` as seen by a square of ``side`` samples and 1.4 times its width, turned by ``angle`` (radians)."""
    n = len(field)
    c, s = np.cos(angle), np.sin(angle)
    k = 1.4*(n-1)/(side-1)
    mid, half = (n-1)/2, (side-1)/2
    way = (k*c, -k*s, mid-k*(c-s)*half+.5-.5*k*(c-s), k*s, k*c, mid-k*(s+c)*half+.5-.5*k*(s+c))
    pad = n//4+2
    wide = np.pad(field, pad, mode="edge") if fill is None else np.pad(field, pad, constant_values=fill)
    way = (*way[:2], way[2]+pad, *way[3:5], way[5]+pad)
    return np.asarray(Image.fromarray(wide.astype(np.float32)).transform((side, side), Image.Transform.AFFINE, way, Image.Resampling.BICUBIC))


def back(field, angle, size):
    """The other way round: from the turned square to ``size`` samples of the terrain."""
    side = len(field)
    c, s = np.cos(angle), np.sin(angle)
    k = (side-1)/(1.4*(size-1))
    mid, half = (side-1)/2, (size-1)/2
    way = (k*c, k*s, mid-k*(c+s)*half+.5-.5*k*(c+s), -k*s, k*c, mid-k*(c-s)*half+.5-.5*k*(c-s))
    return np.asarray(Image.fromarray(field.astype(np.float32)).transform((size, size), Image.Transform.AFFINE, way, Image.Resampling.BICUBIC))


def swing(field, angle):
    """The same square turned about its middle, for a wind that changes direction."""
    n, c, s = len(field), np.cos(angle), np.sin(angle)
    pad = n//4
    m = n/2+pad
    way = (c, -s, m-(c-s)*n/2, s, c, m-(s+c)*n/2)
    wide = np.pad(field, pad, mode="reflect").astype(np.float32)
    return np.asarray(Image.fromarray(wide).transform((n, n), Image.Transform.AFFINE, way, Image.Resampling.BICUBIC))


def shelter(top, calm=CALM):
    """How far each cell lies below the calm air that starts at the highest point upwind. The wind blows to the right."""
    x = np.arange(top.shape[1], dtype=np.float32)*calm
    return np.maximum.accumulate(top+x, axis=1)-x-top


def slump(ground, loose, rounds):
    """Sand steeper than it can rest slides; heights are in cells."""
    for _ in range(rounds):
        top = ground+loose
        south, east = np.gradient(top)
        delta = np.zeros_like(loose)
        for a, b, across in ((np.s_[:-1], np.s_[1:], east), (np.s_[:, :-1], np.s_[:, 1:], south)):
            d = top[a]-top[b]
            steep = np.sqrt(d*d+((across[a]+across[b])/2)**2)+1e-9
            move = np.clip(d*np.maximum(1-REST/steep, 0)*.15, -.2*loose[b], .2*loose[a])
            delta[a] -= move
            delta[b] += move
        loose = loose+delta
    return loose


def press(side):
    """What turns a surface into the extra push of the wind over it, by wave number."""
    along = 2*np.pi*np.fft.rfftfreq(side)[None]
    across = 2*np.pi*np.fft.fftfreq(side)[:, None]
    both = np.hypot(along, across)
    both[0, 0] = 1
    return ((3*along*along+1.5j*along*along)/both*np.exp(-both*both)).astype(np.complex64)


def blow(ground, loose, rounds, delay):
    side = len(ground)
    push = press(side)
    keep = 1-np.exp(-1/delay)
    air = np.full(side, .4, np.float32)
    for _ in range(rounds):
        top = ground+loose
        gap = shelter(top)
        wind = 1+np.fft.irfft2(np.fft.rfft2(top+gap)*push, s=top.shape).astype(np.float32)
        full = (.45*(np.clip(wind, 0, 2.5)*np.clip(1-gap*3, 0, 1))**1.5).T.copy(order="C")
        have = loose.T*.7
        taken = np.empty_like(full)
        # The air fills up or empties towards what it can carry; bare rock has nothing to give.
        for x in range(side):
            taken[x] = np.minimum((full[x]-air)*keep, have[x])
            air = air+taken[x]
        thick = np.minimum(loose, 1)
        loose = np.maximum(loose-taken.T, 0)
        # Grains also roll sideways, which joins crests.
        flow = (top[1:]-top[:-1])*.06*np.minimum(thick[1:], thick[:-1])
        loose[:-1] += flow
        loose[1:] -= flow
        loose = slump(ground, np.maximum(loose, 0), 1)
    return loose


def drift(field, amount, steps, s, mask, seed, tall):
    """``tall`` is the height range over the ground width, both in metres."""
    from .surface import blur, noise
    from .terrain import resample
    n = len(field)
    nothing = {k: np.zeros((n, n), np.float32) for k in MAPS}
    if not amount:
        return field.astype(np.float32), nothing
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    length = .055*6**(s["dune"]/100)                      # one dune over the terrain's width
    side = min(SIDES, key=lambda k: abs(k-min(1.4*CELLS/length, 1.4*(n-1))))
    cell = 1.4/(side-1)                                    # width of a cell over the terrain's width
    up = tall/cell                                         # cells in the whole height range
    # The grid sees the smooth ground; the terrain keeps its own detail wherever the sand is thin.
    seen = blur(ground, max(1, n*cell*.5))
    wind = np.deg2rad(s["windFrom"]+90)                    # compass direction it blows from, to the angle of the rows
    many = length/cell                                     # cells in one dune, at this resolution
    supply = (.25+3.2*(amount/100)**1.5)*many/CELLS
    first = supply*(.4+1.2*noise(side, seed+s["variant"]+5, max(4, round(side/8)), 4, .8))
    parts = [0] if not s["turning"] else [1, -1]*3
    veer = np.deg2rad(s["turning"]*.65)
    rounds = max(1, round(steps*20/len(parts)))
    loose = was = None
    for part in parts:
        angle = wind+part*veer
        bed = turned(seen, angle, side)*up
        if loose is None:
            sand = first
            if mask is not None:
                sand = sand*np.clip(turned(resample(mask, n), angle, side, 0), 0, 1)
            sand = slump(bed, sand.astype(np.float32), 30)
        else:
            sand = np.maximum(swing(loose, angle-was), 0)
        sand = blow(bed, sand.astype(np.float32), rounds, max(.35, .7*many/CELLS))
        loose, was = sand, angle
    sand = slump(bed, sand, 12)
    for _ in range(2):  # the grid's own grain goes; crests stay
        wide = np.pad(sand, 1, mode="edge")
        sand = sand*.5+(wide[:-2, 1:-1]+wide[2:, 1:-1]+wide[1:-1, :-2]+wide[1:-1, 2:])*.125
    calm = np.clip(shelter(bed+sand)/2, 0, 1)
    depth = np.maximum(blur(back(sand, angle, n), max(.5, .7*cell*(n-1))), 0)
    # Sand fills hollows of the rough ground first: its own surface is smooth.
    top = seen*up+depth
    rough = ground*up
    cover = np.clip(depth/.35, 0, 1)
    cover = cover*cover*(3-2*cover)
    new = np.maximum(rough, rough+(top-rough)*cover)
    sharp = blur(new, max(1, n*cell*1.5))
    crest = np.clip((new-sharp)*1.6, 0, 1)*cover
    height = low+new/up*span
    return height.astype(np.float32), {
        "sand": cover.astype(np.float32), "shelter": np.clip(back(calm, angle, n), 0, 1).astype(np.float32),
        "crests": crest.astype(np.float32)}
