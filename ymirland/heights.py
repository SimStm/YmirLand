"""Height tools with one meaning per setting: levels, two heights combined, and cells.

Heights are measured against the terrain's height scale (``relief``), so 100% is the same height in every node."""
import numpy as np

from .node_settings import settings


def cells(size, s, seed):
    """Distance to scattered points: peaks at each point, cracks between them, or one flat height per cell."""
    count = s["cells"]
    rng = np.random.default_rng([seed, s["variant"], count])
    spot = .5+(rng.random((count+2, count+2, 2), np.float32)-.5)*s["jitter"]/100
    tone = rng.random((count+2, count+2), np.float32)
    grid = np.linspace(0, count, size, dtype=np.float32)
    cell = np.minimum(grid.astype(np.int32), count-1)
    y, x = np.meshgrid(grid, grid, indexing="ij")
    j, i = np.meshgrid(cell, cell, indexing="ij")
    near = np.full((size, size), np.inf, np.float32)
    second = near.copy()
    own = np.zeros_like(near)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            p = spot[j+dj+1, i+di+1]
            d = np.hypot(x-(i+di+p[..., 0]), y-(j+dj+p[..., 1]))
            closer = d < near
            second = np.where(closer, near, np.minimum(second, d))
            own = np.where(closer, tone[j+dj+1, i+di+1], own)
            near = np.where(closer, d, near)
    if s["shape"] == "plates":
        return own
    return np.clip(1-near, 0, 1) if s["shape"] == "peaks" else np.clip(second-near, 0, 1)


def merge(a, b, mode):
    if mode == "add":
        return a+b
    if mode == "subtract":
        return a-b
    if mode == "multiply":
        return a*b
    if mode == "screen":
        return 1-(1-a)*(1-b)
    if mode == "max":
        return np.maximum(a, b)
    if mode == "min":
        return np.minimum(a, b)
    if mode == "difference":
        return np.abs(a-b)
    if mode == "overlay":
        return np.where(a < .5, 2*a*b, 1-2*(1-a)*(1-b))
    return b


def apply(node, a, b, mask, size, relief, seed):
    s = settings(node)
    op = node["op"]
    t = node["amount"]/100
    if op == "cellsYL":
        return (cells(size, s, seed)*t*relief).astype(np.float32)
    z = a/relief
    if op == "mergeYL":
        out = merge(z, b/relief, s["mode"])
    else:
        low, high = (float(z.min()), float(z.max())) if s["auto"] else (s["inLow"]/100, s["inHigh"]/100)
        out = np.clip((z-low)/max(high-low, 1e-6), 0, 1)**(100/s["gamma"])
        out = s["outLow"]/100+out*(s["outHigh"]-s["outLow"])/100
    out = z+(out-z)*(t if mask is None else t*mask)
    return (out*relief).astype(np.float32)
