"""The two pictures of a project: its final output in 3D, always from the same place, and seen from above.

Drawn by the core (numpy, no graphics card), so a project saved by the page, the command line or an agent gets the same
pictures. They live inside the document (``preview``: JPEG in base64), where the welcome window and the file manager's
preview handler (``packaging/preview``) read them.
"""
from io import BytesIO

import numpy as np
from PIL import Image

VIEW, MAP = (640, 360), (320, 320)
GRID = 513
SUN = (248, 36)  # compass direction and height in degrees: from the side, so the relief reads
EYE, TARGET, FOCAL = (1.62, 1.72, 2.5), (0., 0., 0.), 2.12  # x east, y up, z south; the ground spans -1 to 1
SKY_TOP, SKY_LOW = np.array((.115, .15, .20)), np.array((.30, .37, .44))
WALL = np.array((.105, .085, .066))


def relief_of(graph, index):
    """The nearest height node that feeds ``index`` (itself when it is one), or None."""
    from .graph import PORTS
    queue, seen = [index], {index}
    while queue:
        j = queue.pop(0)
        node = graph["nodes"][j]
        if PORTS[node["op"]][0] == "h":
            return j
        for port in ("a", "b", "mask", "c"):
            if port in node and node[port] not in seen:
                seen.add(node[port])
                queue.append(node[port])
    return None


def dress(field):
    """Colours for a relief that has none: a satellite ramp by height, rock on the steep ground."""
    from .ramps import tables
    from .surface import steepness
    z = (field-field.min())/max(float(np.ptp(field)), 1e-6)
    ramps = tables()
    names = list(ramps)
    ground = ramps.get("southern-range", ramps[names[0]])
    rock = ramps.get("granite", ramps[names[-1]])
    k = np.clip(z*255, 0, 255).astype(int)
    steep = np.clip((steepness(z)-.45)/.3, 0, 1)[..., None]
    return ground[k]*(1-steep)+rock[k]*steep


def final(ctx, doc):
    """``(heights, colours or None, width in metres or None)`` of the document's output on a grid of up to GRID."""
    from .build import ground_width
    from .terrain import evaluate, generate
    settings = {"seed": 42, "size": 513, "relief": 600, "roughness": 60, "erosion": 4, **doc.get("terrain", {})}
    settings = {k: settings[k] for k in ("seed", "size", "relief", "roughness", "erosion")}
    settings["size"] = min(settings["size"], GRID)
    graph = doc.get("graph")
    if not graph:
        return generate(**settings), None, None
    ground = relief_of(graph, graph["output"])
    also = {} if ground is None or ground == graph["output"] else {ground: None}
    field, image, kind = evaluate(graph, render="fields", also=also, checkpoint_dir=ctx.home.path/"cache"/"erosion",
                                  **settings)
    if kind != "h":
        field = also[ground] if also else np.zeros(field.shape[:2], np.float32)
        if image.ndim == 2:
            image = np.repeat(np.clip(image, 0, 1)[..., None], 3, axis=2)
    return field, image, ground_width(graph, None)


def linear(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)


def shown(c):
    """Filmic curve and sRGB, as the 3D view uses."""
    c = np.clip(c, 0, None)
    c = np.clip(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14), 0, 1)
    return np.where(c <= .0031308, c*12.92, 1.055*c**(1/2.4)-.055)


def sample(field, u, v):
    """Bilinear reading at grid coordinates (column ``u``, row ``v``)."""
    n, m = field.shape[:2]
    u, v = np.clip(u, 0, m-1.001), np.clip(v, 0, n-1.001)
    i, j = u.astype(np.int32), v.astype(np.int32)
    s, t = u-i, v-j
    if field.ndim == 3:
        s, t = s[..., None], t[..., None]
    return (field[j, i]*(1-s)+field[j, i+1]*s)*(1-t)+(field[j+1, i]*(1-s)+field[j+1, i+1]*s)*t


def light(y):
    """Sun with shadows plus sky, per grid point; ``y`` in the units of the scene (the ground is 2 wide)."""
    from .shading import visibility
    n = len(y)
    step = 2/(n-1)
    south, east = np.gradient(y, step)
    inverse = 1/np.sqrt(1+east*east+south*south)
    turn, height = np.radians(SUN)
    dx, dz, up = np.sin(turn), -np.cos(turn), np.tan(height)
    facing = np.clip((-east*dx-south*dz)*np.cos(height)*inverse+np.sin(height)*inverse, 0, None)
    # The highest ground towards the sun, compared with the sun's own slope; half the grid is enough for shadows.
    from .terrain import resample
    small = y[::2, ::2] if n > 300 else y
    m = len(small)
    pixel = 2/(m-1)
    padded = np.pad(small, m, constant_values=-99.)
    over = np.full_like(small, -9.)
    far, reach = 1., float(np.ptp(y))/up/pixel
    while far < min(m*1.4, reach+2):
        c, r = dx*far, dz*far
        i, j = int(np.floor(c)), int(np.floor(r))
        s, t = c-i, r-j
        near = [padded[m+j+q:2*m+j+q, m+i+k:2*m+i+k] for q in (0, 1) for k in (0, 1)] if max(abs(i), abs(j)) < m-1 else None
        if near is None:
            break
        ground = (near[0]*(1-s)+near[1]*s)*(1-t)+(near[2]*(1-s)+near[3]*s)*t
        np.maximum(over, (ground-small)/(far*pixel), out=over)
        far *= 1.09
    over = resample(over.astype(np.float32), n)
    lit = np.clip((up-over)/.10+.5, 0, 1)
    sky = visibility(y.astype(np.float32), step)
    sun = (facing*lit)[..., None]*np.array((2.75, 2.45, 2.0))
    return sun+(sky*(.55+.45*inverse))[..., None]*np.array((.62, .72, .86))


def scene(field, width):
    """Heights in scene units: true scale, lifted when the relief would be too flat to see and capped when too tall."""
    z = field-field.min()
    top = float(z.max())*2/(width or 2000)
    if top <= 1e-6:
        return np.zeros_like(field, np.float32)
    return (z*(min(max(top, .16), .85)/float(z.max()))).astype(np.float32)


def view(y, colour, lit, size=VIEW, over=2):
    """The relief as a block, from EYE. Vertical lines stay vertical (the lens is shifted, not tilted), so each column
    of the picture is one walk over the ground and hidden parts are found with a running maximum."""
    w, h = size[0]*over, size[1]*over
    n = len(y)
    eye, target = np.array(EYE), np.array(TARGET)
    ahead = (target-eye)[[0, 2]]
    distance = float(np.hypot(*ahead))
    ahead = ahead/distance
    right = np.array((-ahead[1], ahead[0]))
    across = (np.arange(w)+.5-w/2)/(h/2)/FOCAL
    level = (h/2-np.arange(h)-.5)/(h/2)/FOCAL+(target[1]-.37-eye[1])/distance
    depth = np.geomspace(distance-1.45, distance+1.45, 1500)
    x = eye[0]+depth[:, None]*(ahead[0]+right[0]*across)
    z = eye[2]+depth[:, None]*(ahead[1]+right[1]*across)
    inside = (np.abs(x) <= 1) & (np.abs(z) <= 1)
    ground = sample(y, (x+1)*(n-1)/2, (z+1)*(n-1)/2)
    rise = np.where(inside, (ground-eye[1])/depth[:, None], -np.inf)
    best = np.maximum.accumulate(rise, axis=0)
    floor = -.11
    share = np.linspace(0, 1, h)[:, None, None]
    picture = np.repeat(linear(SKY_TOP)*(1-share)+linear(SKY_LOW)*share, w, axis=1)*1.1
    entered = inside.any(axis=0)
    first = inside.argmax(axis=0)
    paint = colour*lit
    for c in np.nonzero(entered)[0]:
        k = np.searchsorted(best[:, c], level)
        near = first[c]
        hit = (k < len(depth)) & (k > near)
        a = np.maximum(k[hit]-1, near)
        b = k[hit]
        part = np.clip((level[hit]-best[a, c])/np.maximum(rise[b, c]-best[a, c], 1e-9), 0, 1)
        # Where a ridge hides the ground behind it the walk jumps: read the far side, not a mix of both.
        part = np.where(rise[a, c] < best[a, c]-1e-9, 1, part)
        px, pz = x[a, c]+(x[b, c]-x[a, c])*part, z[a, c]+(z[b, c]-z[a, c])*part
        picture[hit, c] = sample(paint, (px+1)*(n-1)/2, (pz+1)*(n-1)/2)
        side = (k <= near) & (level >= (floor-eye[1])/depth[near])
        shade = 1.5 if abs(x[near, c]) > abs(z[near, c]) else .85
        bands = level[side]*depth[near]+eye[1]
        picture[side, c] = linear(WALL)[None]*8*shade*(.92+.08*np.sin(bands*70)[:, None])
    out = shown(picture*.92)
    return out.reshape(size[1], over, size[0], over, 3).mean(axis=(1, 3))


def above(colour, lit, size=MAP):
    picture = shown(colour*lit*.92)
    image = Image.fromarray(np.rint(picture*255).astype(np.uint8))
    return np.asarray(image.resize(size, Image.Resampling.LANCZOS))/255


def jpeg(picture, quality=86):
    buffer = BytesIO()
    Image.fromarray(np.rint(np.clip(picture, 0, 1)*255).astype(np.uint8)).save(buffer, "JPEG", quality=quality,
                                                                              optimize=True)
    return buffer.getvalue()


def pictures(ctx, doc, width=None):
    """``{"view": JPEG bytes, "map": JPEG bytes}`` of the document's final output."""
    field, image, real = final(ctx, doc)
    if len(field) > GRID:
        from .terrain import resample
        field, image = resample(field, GRID), None if image is None else resample(image, GRID)
    y = scene(field.astype(np.float32), real or width)
    colour = linear(dress(field) if image is None else image).astype(np.float32)
    lit = light(y).astype(np.float32)
    return {"view": jpeg(view(y, colour, lit)), "map": jpeg(above(colour, lit))}
