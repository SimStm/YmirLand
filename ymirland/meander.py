"""Rivers that wander: bends grow, move downstream and cut themselves off, and the old beds stay in the plain.

The river is a line of points. Each point moves sideways by the bend it is in and by the bends upstream of it, after
Howard and Knutson (1984): water that was turned keeps pushing on the bank further down. Lengths are fractions of the
terrain's width, heights fractions of its range.
"""
import numpy as np
from PIL import Image, ImageDraw

MAPS = ("water", "oldBeds", "oxbows", "plain", "bars")


def stems(ground, many):
    """The ``many`` longest rivers of the terrain, from source to mouth, as lists of (row, column)."""
    from .erosion import drain, ranks, routes
    n = len(ground)
    rng = np.random.default_rng(11)
    w = drain(ground, np.full_like(ground, 2), 6*n)
    target, _ = routes(w, rng, 12)
    levels = ranks(target)
    area = np.ones(n*n, np.float32)
    for cells in levels[:0:-1]:
        np.add.at(area, target[cells], area[cells])
    # For every cell, the donor that brings most water.
    order = np.argsort(area, kind="stable")
    order = order[target[order] != order]
    best = np.full(n*n, -1, np.int64)
    best[target[order]] = order
    found, taken = [], np.zeros(n*n, bool)
    for mouth in np.argsort(-np.where(target == np.arange(n*n), area, 0), kind="stable")[:200*many]:
        line, at = [], mouth
        while at >= 0 and area[at] > .0006*n*n:
            line.append(at)
            at = best[at]
        line = np.array(line[::-1])
        if len(line) < n/6:
            continue
        y, x = line//n, line % n
        if taken[line].any():
            continue
        found.append(np.stack([x, y], 1)/(n-1))
        for dy in range(-n//10, n//10+1, 2):  # the next river keeps its distance
            for dx in range(-n//10, n//10+1, 2):
                taken[np.clip(y+dy, 0, n-1)*n+np.clip(x+dx, 0, n-1)] = True
        if len(found) == many:
            break
    return found


def respace(line, level, gap):
    """The same line with points ``gap`` apart, and the level carried along."""
    long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    at = np.linspace(0, long[-1], max(8, round(long[-1]/gap)+1))
    return np.stack([np.interp(at, long, line[:, k]) for k in (0, 1)], 1), np.interp(at, long, level)


def soften(line, rounds):
    for _ in range(rounds):
        line = np.concatenate([line[:1], line[:-2]*.25+line[1:-1]*.5+line[2:]*.25, line[-1:]])
    return line


def bends(line, width):
    """Unit normals, and curvature times the river's width."""
    way = np.gradient(line, axis=0)
    long = np.maximum(np.hypot(*way.T), 1e-12)
    way /= long[:, None]
    turn = np.gradient(np.unwrap(np.arctan2(way[:, 1], way[:, 0])))/long
    return np.stack([-way[:, 1], way[:, 0]], 1), turn*width


def shortcuts(line, level, width, lost):
    """Where two reaches almost touch, the river takes the short way; the loop goes to ``lost``."""
    apart = 1.25*width
    at = 0
    while at < len(line)-8:
        far = np.hypot(*(line[at+8:]-line[at]).T)
        near = np.flatnonzero(far < apart)
        if len(near):
            end = at+8+int(near[-1])
            if end-at < len(line)*.6:
                lost.append(line[at:end+1])
                line, level = np.delete(line, np.s_[at+1:end], 0), np.delete(level, np.s_[at+1:end])
        at += 1
    return line, level


def wander(line, level, width, rounds, hold, bed, rng, snap):
    """Move the river ``rounds`` times. ``hold`` tells how freely the banks at a place give way (0 to 1)."""
    gap = .55*width
    line, level = respace(line, level, gap)
    memory = np.exp(-gap/(1.4*width))  # bends about 14 widths long grow fastest
    # Small bends to start from.
    normal, _ = bends(line, width)
    rough = np.convolve(rng.normal(0, 1, len(line)+8), np.ones(9)/9, "valid")
    line = line+normal*(rough*width*.8*np.minimum(1, np.minimum(np.arange(len(line)), np.arange(len(line))[::-1])/12))[:, None]
    for step in range(rounds):
        normal, turn = bends(soften(line, 1), width)
        turn = np.clip(turn, -.6, .6)
        push = np.empty_like(turn)
        before = 0.
        for i, t in enumerate(turn):  # what the bends upstream still do here
            before = before*memory+t*(1-memory)
            push[i] = before
        speed = 2.5*push-turn
        ends = np.minimum(1, np.minimum(np.arange(len(line)), np.arange(len(line))[::-1])/10)
        outward = normal*np.sign(-speed)[:, None]
        move = -speed*width*.8*ends*hold(line+outward*width, level)
        # Banks are never even: straight reaches start to bend too.
        move += np.convolve(rng.normal(0, .02*width, len(line)+8), np.ones(9)/3, "valid")*ends
        line = np.clip(line+normal*np.clip(move, -.3*width, .3*width)[:, None], -.02, 1.02)
        lost = []
        line, level = shortcuts(line, level, width, lost)
        line, level = respace(soften(line, 1), level, gap)
        # Where the ground is lower the river sinks to it, and water never climbs on its way.
        level = level+.15*(np.minimum.accumulate(np.minimum(level, bed(line)))-level)
        snap(step, line, level, lost)
    return line, level


def draw(image, line, width, value):
    """A thick line with round joints. ``value`` is one number or one per point."""
    n = image.size[0]
    pen = ImageDraw.Draw(image)
    points = [tuple(p) for p in (line*(n-1)).tolist()]
    r = max(.5, width*(n-1)/2)
    if np.ndim(value) == 0:
        pen.line(points, fill=float(value), width=max(1, round(2*r)), joint="curve")
        return
    for (a, b), v in zip(zip(points, points[1:]), value.tolist()):
        pen.line([a, b], fill=v, width=max(1, round(2*r)))
        pen.ellipse([b[0]-r, b[1]-r, b[0]+r, b[1]+r], fill=v)


def nearest(seeds):
    """For every cell, the flat index of the nearest seed (jump flooding)."""
    n = len(seeds)
    y, x = np.indices(seeds.shape, dtype=np.int32)
    ny, nx = np.where(seeds, y, -4*n), np.where(seeds, x, -4*n)
    far = (y-ny)**2+(x-nx)**2
    step = 2**int(np.ceil(np.log2(n))-1)
    while step:
        for dy in (-step, 0, step):
            for dx in (-step, 0, step):
                if dy == dx == 0:
                    continue
                to = np.s_[max(0, -dy):n-max(0, dy), max(0, -dx):n-max(0, dx)]
                of = np.s_[max(0, dy):n-max(0, -dy), max(0, dx):n-max(0, -dx)]
                cy, cx = ny[of], nx[of]
                d = (y[to]-cy)**2+(x[to]-cx)**2
                near = d < far[to]
                far[to][near] = d[near]
                ny[to][near], nx[to][near] = cy[near], cx[near]
        step //= 2
    return np.clip(ny, 0, n-1)*n+np.clip(nx, 0, n-1), np.sqrt(far.astype(np.float32))/(n-1)


def flow(field, amount, steps, s, mask, seed, tall):
    """``tall`` is the height range over the ground width, both in metres."""
    from .rockfall import gather
    from .surface import blur
    from .terrain import resample
    n = len(field)
    none = {k: np.zeros((n, n), np.float32) for k in MAPS}
    if not amount:
        return field.astype(np.float32), none
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    small = resample(ground, min(n, 257))
    calm = blur(small, 2)
    rng = np.random.default_rng([seed, s["variant"], 53])
    width = .0025*12**(s["river"]/100)
    deep = min(.2, width/10/max(tall, 1e-3)*(.4+1.6*s["bed"]/100))
    n_work = min(n, 1025)
    floor = Image.new("F", (n_work, n_work), -9)
    age = Image.new("F", (n_work, n_work), 0)
    lakes = Image.new("F", (n_work, n_work), 0)
    water = Image.new("F", (n_work, n_work), 0)
    rounds = round(36*steps*(amount/100)**1.6)+1
    ends = []
    for line in stems(calm, s["rivers"]):
        line = soften(line, 6)
        # A torrent runs straight: the river starts to wander where the ground gets gentle.
        rise = soften(gather(calm, line[:, 0], line[:, 1])[:, None], 30)[:, 0]
        steep = -np.gradient(rise)/np.maximum(np.hypot(*np.gradient(line, axis=0).T), 1e-9)*tall
        rough = np.flatnonzero(steep > .1)
        if len(rough) and len(line)-rough[-1] > 20:
            line = line[rough[-1]:]
        elif len(rough):
            line = line[len(line)//2:]
        level = np.minimum.accumulate(gather(calm, line[:, 0], line[:, 1]))-deep
        level = soften(level[:, None], 20)[:, 0]
        ends.append((line, level))
    if not ends:
        return field.astype(np.float32), none
    firm = max(.004, (.012+.1*(1-s["banks"]/100)**2)*min(1, .3/max(tall, 1e-3)))

    def hold(at, level):
        free = 1/(1+(np.maximum(gather(small, at[:, 0], at[:, 1])-level-deep, 0)/firm)**2)
        return free if mask is None else free*gather(mask, at[:, 0], at[:, 1])

    def bed(at):
        return gather(calm, at[:, 0], at[:, 1])-deep

    for k, (line, level) in enumerate(ends):
        def snap(step, line, level, lost):
            for loop in lost:
                draw(lakes, loop, width*.8, 1+step/rounds)
            if step % 2 == 0 or step == rounds-1 or lost:
                draw(floor, line, width*2.2, level)
                draw(age, line, width*1.5, (step+1)/rounds)
                if not lost:
                    draw(lakes, line, width*1.5, 0)
        line, level = wander(line, level, width, rounds, hold, bed, rng, snap)
        draw(water, line, width, 1)
        ends[k] = line
    floor, age, lakes, water = (np.asarray(v, np.float32) for v in (floor, age, lakes, water))
    swept = floor > -9
    m = min(n_work, 513)
    thin = Image.fromarray(np.where(swept, floor, 0)).resize((m, m), Image.Resampling.NEAREST), Image.fromarray(swept).resize((m, m), Image.Resampling.NEAREST)
    where, away = nearest(np.asarray(thin[1]))
    level = np.asarray(thin[0]).ravel()[where].reshape(m, m)
    level, away = resample(blur(level, 7), n), resample(away, n)
    fine = lambda v: np.clip(blur(resample(v, n), max(.7, .7*n/n_work)), 0, 2)
    plain, water, lakes = fine(swept.astype(np.float32)), fine(water), fine(np.maximum(lakes-1, 0)**.8)*(1-fine(water))  # old ones have silted up
    age = resample(blur(age, 1), n)
    # The plain lies one river depth above the bed, with low ridges where the bends moved step by step.
    rounds_seen = age*rounds/6
    ridges = np.sin(rounds_seen*2*np.pi/3)*.12*np.clip(age*1.4-.2, 0, 1)
    top = level+deep*(1+ridges)
    wall = (.25+.75*s["banks"]/100)*2.2/max(tall, 1e-3)*.5   # valley sides, as rise of the range over the width
    side = top+wall*np.maximum(away-width*.2, 0)*(1+(away/(6*width))**2)  # far slopes stay as they were
    lower = np.minimum(ground, side)
    # Lower ground next to the river fills up to the plain.
    lower = lower+np.maximum(top-ground, 0)*np.exp(-(away/(2.5*width))**2)
    height = lower+(np.minimum(top, lower+deep)-lower)*np.clip(plain, 0, 1)
    height = height-deep*water-deep*.55*lakes
    return (low+height*span).astype(np.float32), {
        "water": np.clip(water, 0, 1), "oldBeds": np.clip(age, 0, 1)*np.clip(plain, 0, 1), "oxbows": np.clip(lakes, 0, 1),
        "plain": np.clip(plain, 0, 1), "bars": np.clip((age-.9)*10, 0, 1)*(1-np.clip(water*1.5, 0, 1))}
