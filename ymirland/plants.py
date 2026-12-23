"""Plants that follow one another: grass, then shrubs, then young trees, then old forest; and places where they die.

Every species has the heights, slopes and moisture it accepts. The next one needs the ground the one before prepared and
takes its light away. Storms, fire and drought open dead zones, where the chain starts again. Covers go from 0 to 1.
"""
import numpy as np

MAPS = ("forest", "young", "shrubs", "grass", "dead")
# altitude limit (share of the tree line), slope limit (tangent), moisture wanted, growth per step, seeds' reach, height
KINDS = {
    "grass":  (1.35, 1.10, .25, .55, 3, .03),
    "shrubs": (1.15, .95, .35, .32, 2, .14),
    "young":  (1.02, .80, .50, .32, 3, .55),
    "forest": (.95, .65, .62, .24, 2, 1.),
}


def grow(field, amount, steps, s, mask, seed, tall):
    """``tall`` is the height range over the ground width, both in metres."""
    from .surface import blur, noise, wetness
    from .terrain import resample
    n = len(field)
    none = {k: np.zeros((n, n), np.float32) for k in MAPS}
    if not amount:
        return field.astype(np.float32), none
    low, span = float(field.min()), max(float(np.ptp(field)), 1e-6)
    full = ((field-low)/span).astype(np.float32)
    m = min(n, 513)
    z = resample(full, m)
    rng = np.random.default_rng([seed, s["variant"], 91])
    south, east = np.gradient(blur(z, 1), 1/(m-1))
    slope = np.hypot(south, east)*tall
    # Slopes that face the sun dry out; hollows and stream sides keep their water.
    a = np.deg2rad(s["sun"])
    facing = (-east*np.sin(a)+south*np.cos(a))*tall/np.sqrt(1+slope*slope)
    spots = noise(m, seed+s["variant"]+21, 7, 6, .6)
    wet = np.clip(s["moisture"]/100+.75*(wetness(z)-.42)-.3*facing+.5*(spots-.5), 0, 1)
    line = s["treeLine"]/100+.12*(noise(m, seed+22, 5, 5, .6)-.5)
    clumps = noise(m, seed+s["variant"]+23, max(6, round(60-48*s["clumps"]/100)), 5, .65)
    size = m/1025
    fits, cover = {}, {}
    for name, (top, steep, water, _, _, _) in KINDS.items():
        fit = (np.clip((line*top-z)/.1, 0, 1)*np.clip((steep-slope)/.25, 0, 1)*np.clip((z-s["shore"]/100)/.015, 0, 1)
               * np.clip(1-np.abs(np.maximum(water-wet, 0))*2.6, 0, 1))
        if name != "grass":
            fit = fit*np.clip((clumps-.36+.25*amount/100)*4, 0, 1)
        if mask is not None:
            fit = fit*resample(mask, m)
        fits[name] = fit.astype(np.float32)
        cover[name] = fit*(rng.random((m, m), np.float32) < (.3 if name == "grass" else .012))*.5
    dead = np.zeros((m, m), np.float32)
    order = list(KINDS)
    most = .25+.75*amount/100
    harm = s["deadZones"]/100
    y, x = np.indices((m, m), dtype=np.float32)/(m-1)
    for step in range(steps):
        shade = np.zeros((m, m), np.float32)
        for name in order[::-1]:
            _, _, _, rate, reach, _ = KINDS[name]
            now = cover[name]
            seeds = blur(now, max(.6, reach*size*2))+.02*now
            room = np.maximum(fits[name]*most*(1-shade)-now, 0)
            before = order[order.index(name)-1] if name != "grass" else None
            # The ground has to be ready: what grew there before left soil.
            ready = 1 if before is None else np.minimum(1, .1+1.6*np.maximum(cover[before], dead*.7)+now*2)
            now = now+np.minimum(room, rate*ready*(now+2.2*seeds)*(1-.6*dead))
            now = np.where(now > fits[name]*(1-shade), now*.75+.25*fits[name]*(1-shade), now)
            cover[name] = now.astype(np.float32)
            shade = np.minimum(1, shade+now*(.95 if name in ("forest", "young") else .55))
        dead *= .9
        if harm and step >= steps*.35:
            for _ in range(rng.poisson(1.2+5*harm)):
                px, py, wide = rng.random(), rng.random(), rng.uniform(.012, .035+.07*harm)
                turn, long = rng.uniform(0, np.pi), rng.uniform(1, 2.6)
                far = wide*1.75*long
                box = tuple(slice(max(0, int((p-far)*(m-1))), max(1, int((p+far)*(m-1))+2)) for p in (py, px))
                gx, gy = x[box]-px, y[box]-py
                u, v = (gx*np.cos(turn)+gy*np.sin(turn))/long, -gx*np.sin(turn)+gy*np.cos(turn)
                hit = np.clip((wide*(.45+1.3*clumps[box])-np.hypot(u, v))/(wide*.25), 0, 1)
                # Dry slopes burn easily; wet hollows resist.
                hit = hit*np.clip(1.35-wet[box], .25, 1)
                fallen = hit*(cover["forest"][box]+.8*cover["young"][box]+.35*cover["shrubs"][box])
                dead[box] = np.maximum(dead[box], np.minimum(1, fallen*1.5))
                for name in order:
                    cover[name][box] *= 1-(.5 if name == "grass" else .95)*hit
    grown = {k: np.clip(resample(v.astype(np.float32), n), 0, 1) for k, v in cover.items()}
    dead = np.clip(resample(dead, n), 0, 1)
    height = field.astype(np.float32)
    if s["canopy"]:
        # Trees stand out of the ground, single where they are few and one roof where they are many.
        crowns = np.zeros((n, n), np.float32)
        single = crown_field(n, seed+s["variant"], max(2.2, .0032*(n-1)))
        for name, (_, _, _, _, _, high) in KINDS.items():
            c = grown[name]
            crowns += high*np.clip(c*1.6-.25, 0, 1)*(.45+.55*single if high > .1 else 1)
        crowns += .25*dead*single
        height = height+crowns*.0055*(s["canopy"]/50)/max(tall, 1e-3)*span
    return height.astype(np.float32), {**grown, "dead": dead}


def crown_field(n, seed, apart):
    """Round tree tops, about ``apart`` samples from one another: 1 in the middle of each, 0 between them."""
    rng = np.random.default_rng([seed, 5])
    cells = max(2, round((n-1)/apart))
    px, py = rng.random((2, cells+2, cells+2), np.float32)
    size = rng.uniform(.65, 1, (cells+2, cells+2)).astype(np.float32)
    at = np.arange(n, dtype=np.float32)*cells/(n-1)
    i = np.minimum(at.astype(np.int32), cells-1)
    f = at-i
    out = np.zeros((n, n), np.float32)
    for dy in range(3):
        for dx in range(3):
            k = np.ix_(i+dy, i+dx)
            y = dy-1+py[k]*.8+.1-f[:, None]
            x = dx-1+px[k]*.8+.1-f[None]
            out = np.maximum(out, size[k]*np.sqrt(np.maximum(1-(x*x+y*y)/(.62*size[k]**2), 0)))
    return out
