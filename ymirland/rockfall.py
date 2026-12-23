"""Rock that breaks off steep faces, falls, rolls and comes to rest, piece by piece.

Every piece is followed on its own. Small ones end as gravel, large ones as single stones with flat faces. Positions are
fractions of the terrain's side and heights fractions of its range, so the same seed gives the same fall at any grid size.
"""
import numpy as np

MAPS = ("stones", "gravel", "paths", "scars")


def gather(field, x, y):
    """Bilinear value at positions from 0 to 1."""
    n = len(field)
    gx, gy = np.clip(x, 0, 1)*(n-1), np.clip(y, 0, 1)*(n-1)
    i, j = np.minimum(gx.astype(np.int32), n-2), np.minimum(gy.astype(np.int32), n-2)
    u, v = gx-i, gy-j
    k = j*n+i
    flat = field.ravel()
    return (flat[k]*(1-u)+flat[k+1]*u)*(1-v)+(flat[k+n]*(1-u)+flat[k+n+1]*u)*v


def scatter(shape, x, y, weight):
    n = shape
    k = np.rint(np.clip(y, 0, 1)*(n-1)).astype(np.int64)*n+np.rint(np.clip(x, 0, 1)*(n-1)).astype(np.int64)
    return np.bincount(k, weight, n*n).reshape(n, n).astype(np.float32)


def travel(ground, x, y, rough, bounce, steps, rng):
    """Follow the pieces downhill. Returns where they stopped and how often each place was crossed."""
    n = len(ground)
    south, east = np.gradient(ground, 1/(n-1))
    vx, vy = (np.zeros_like(x) for _ in range(2))
    ways = np.zeros((n, n), np.float32)
    live = np.arange(len(x))
    pace = .0022
    for step in range(steps):
        if not len(live):
            break
        px, py = x[live], y[live]
        gx, gy = gather(east, px, py), gather(south, px, py)
        slope = np.hypot(gx, gy)
        # Gravity along the slope against friction; a stone also kicks sideways when it hits the ground.
        speed = np.hypot(vx[live], vy[live])
        kick = bounce*speed*.35
        ax = vx[live]-.34*gx+rng.normal(0, 1, len(live)).astype(np.float32)*kick
        ay = vy[live]-.34*gy+rng.normal(0, 1, len(live)).astype(np.float32)*kick
        fast = np.hypot(ax, ay)
        slow = np.maximum(fast-.34*rough[live], 0)*(.86+.1*bounce)
        ax, ay = ax/np.maximum(fast, 1e-6)*slow, ay/np.maximum(fast, 1e-6)*slow
        move = np.minimum(slow, 1.6)/np.maximum(slow, 1e-6)*pace
        x[live], y[live] = px+ax*move, py+ay*move
        vx[live], vy[live] = ax, ay
        ways += scatter(n, x[live], y[live], np.minimum(slow, 1))
        inside = (x[live] > 0) & (x[live] < 1) & (y[live] > 0) & (y[live] < 1)
        live = live[inside & ((slow > .02) | (slope > rough[live]))]
    return x, y, ways


def stamp(pile, cover, ground, x, y, radius, rng):
    """Draw each stone as a block with flat faces, a third of it sunk in the ground."""
    n = len(pile)
    order = np.argsort(radius, kind="stable")
    x, y, radius = x[order]*(n-1), y[order]*(n-1), radius[order]*(n-1)
    turn = rng.uniform(0, np.pi, len(x)).astype(np.float32)
    long = rng.uniform(.62, 1, len(x)).astype(np.float32)
    tall = rng.uniform(.55, 1.05, len(x)).astype(np.float32)
    lean = rng.uniform(-.9, .9, (2, len(x))).astype(np.float32)
    flat_pile, flat_cover = pile.ravel(), cover.ravel()
    reach = np.ceil(radius*1.05).astype(np.int32)
    for size in np.unique(reach):
        every = np.flatnonzero(reach == size)
        square = (2*size+1)**2
        gap = np.arange(-size, size+1)
        dy, dx = (g.ravel()[None] for g in np.meshgrid(gap, gap, indexing="ij"))
        for part in np.array_split(every, max(1, len(every)*square//4_000_000+1)):
            cx, cy = np.rint(x[part]).astype(np.int32), np.rint(y[part]).astype(np.int32)
            col, row = cx[:, None]+dx, cy[:, None]+dy
            ok = (col >= 0) & (col < n) & (row >= 0) & (row < n)
            px, py = (col-x[part, None])/radius[part, None], (row-y[part, None])/radius[part, None]
            c, s = np.cos(turn[part, None]), np.sin(turn[part, None])
            u, v = px*c+py*s, (-px*s+py*c)/long[part, None]
            # Faces: four sides, four cut corners and a leaning top.
            side = np.maximum.reduce([np.abs(u), np.abs(v), (np.abs(u)+np.abs(v))*.84])
            top = np.minimum((1-side)*1.9, .6+lean[0, part, None]*u+lean[1, part, None]*v)
            high = top*tall[part, None]
            keep = ok & (high > 0)
            k = (row*n+col)[keep]
            np.maximum.at(flat_pile, k, (high*radius[part, None])[keep].astype(np.float32))
            np.maximum.at(flat_cover, k, np.minimum(1, high[keep]*4).astype(np.float32))


def fall(field, amount, steps, s, mask, seed, aspect):
    """``aspect`` is the ground width over the height range: a stone is as tall as it is wide in metres."""
    from .erosion import settle
    from .surface import blur, noise
    from .terrain import unit
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    ground = ((field-low)/span).astype(np.float32)
    n = len(ground)
    nothing = {k: np.zeros((n, n), np.float32) for k in MAPS}
    if not amount:
        return field.astype(np.float32), nothing
    rng = np.random.default_rng([seed, s["variant"], 77])
    smooth = blur(ground, max(1, n/400))
    south, east = np.gradient(smooth, 1/(n-1))
    steep = np.hypot(south, east)
    hold = .5+.035*s["angle"]  # rise of the whole range over the width
    loose = np.clip(steep/hold-1, 0, 1)*np.clip((noise(n, seed+s["variant"]+7, 10, 5, .6)-.38)*5, 0, 1)
    if mask is not None:
        loose = loose*mask
    if float(loose.max()) <= 0:
        return field.astype(np.float32), nothing
    chance = np.cumsum(loose.ravel(), dtype=np.float64)
    count = round(2000+118000*(s["count"]/100)**2)
    waves = 3
    gravel, paths, scars = (np.zeros((n, n), np.float32) for _ in range(3))
    rest = []
    largest = .0012+.011*(s["stone"]/100)**1.7  # radius over the width
    for wave in range(waves):
        many = count//waves
        cell = np.searchsorted(chance, rng.random(many)*chance[-1])
        x = ((cell % n)+rng.uniform(-.5, .5, many)).astype(np.float32)/(n-1)
        y = ((cell//n)+rng.uniform(-.5, .5, many)).astype(np.float32)/(n-1)
        scars += scatter(n, x, y, np.ones(many))
        # Many small pieces, few large ones. Large ones roll over what stops the small ones.
        radius = (largest*np.minimum(1, .12*rng.random(many)**-.42)).astype(np.float32)
        rough = hold*(1.05-.5*radius/largest)*(rng.uniform(.6, 1.7, many)**1.5).astype(np.float32)
        now = blur(ground+gravel, 1.2*n/1025) if n > 129 else ground+gravel
        x, y, ways = travel(now, x, y, rough, s["bounce"]/100, 60+12*steps, rng)
        paths += ways
        stays = (x > 0) & (x < 1) & (y > 0) & (y < 1)
        x, y, radius = x[stays], y[stays], radius[stays]
        fine = scatter(n, x, y, radius**2/largest**2)
        rest.append((x, y, radius))
        # Gravel spreads into aprons at the angle it can hold.
        dust = blur(fine, max(1, 7*n/1025))
        volume = .0065*(amount/100)*(s["gravel"]/50)/waves
        dust = dust/max(float(np.percentile(dust[dust > 0], 97)), 1e-9)*volume*4 if (dust > 0).any() else dust
        gravel = settle(ground, np.minimum(gravel+dust, .12).astype(np.float32), hold*.8, 24, 65)
    x, y, radius = (np.concatenate(v) for v in zip(*rest))
    pile, cover = (np.zeros((n, n), np.float32) for _ in range(2))
    big = radius*(n-1) > .9  # smaller than a cell: only gravel
    stamp(pile, cover, ground, x[big], y[big], radius[big], rng)
    scars = blur(scars, max(1.2, 3*n/1025))
    scars = np.clip(scars/max(float(np.percentile(scars, 99)), 1e-9), 0, 1)
    # What fell is missing above: faces wear back, more where more broke off.
    lost = scars*(.4+.6*noise(n, seed+3, 40, 5, .7))
    taken = float(gravel.sum())/max(float(lost.sum()), 1e-9)
    height = ground+gravel-lost*min(taken, .05)+pile/(n-1)*aspect*(amount/100)**.3
    paths = np.log1p(blur(paths, max(1, 1.2*n/1025)))
    return (low+height*span).astype(np.float32), {
        "stones": cover, "gravel": np.clip(gravel/max(float(np.percentile(gravel, 99)), 1e-9), 0, 1),
        "paths": unit(paths), "scars": scars}
