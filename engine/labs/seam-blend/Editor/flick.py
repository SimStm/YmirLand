"""flick.py <captures/flick>: patches that blink. For three pictures in a row, each point of a surface is followed; blink = the middle one against the mean of its neighbours (a slow change gives zero)."""
import sys, numpy as np
from concurrent.futures import ProcessPoolExecutor

root = sys.argv[1] + "/"; L = open(root + "info.txt").read().split("\n"); w, h, steps = map(int, L[0].split()); vp = {}
for l in L[1:]:
    if l: p = l.split(); vp[p[0], int(p[1])] = np.array(list(map(float, p[2:]))).reshape(4, 4)
tags = ["fx0_sh0", "fx1_sh0", "fx0_sh1", "fx1_sh1", "fx1_sh2"]
def blur(a, r=3):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in range(a.ndim)], mode="edge"), ax, dtype=np.float64); n = a.shape[ax]; a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a.astype(np.float32)
def tap(a, x, y):
    x0 = np.clip(np.floor(x).astype(int), 0, w - 2); y0 = np.clip(np.floor(y).astype(int), 0, h - 2); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy
def view(v):
    place = [np.fromfile(root + f"{v}_{i}_place.float", np.float32).reshape(h, w, 4) for i in range(steps)]; row = np.arange(h)[:, None]
    def to(a, i): c = a[..., :3] @ vp[v, i][:, :3].T + vp[v, i][:, 3]; n = c[..., :2] / np.maximum(c[..., 3:], 1e-6); return (n[..., 0] * .5 + .5) * w - .5, (n[..., 1] * .5 + .5) * h - .5
    y0 = to(place[0], 0)[1]; good = place[0][..., 3] > 0; flip = np.abs(y0 - row)[good].mean() > np.abs(h - 1 - y0 - row)[good].mean(); maps = []
    for i in range(1, steps - 1):
        a = place[i]; ok = a[..., 3] > 0; m = []
        for j in (i - 1, i + 1):
            x, y = to(a, j); y = h - 1 - y if flip else y; ok = ok & (x > 4) & (x < w - 5) & (y > 4) & (y < h - 5); x = np.clip(x, 0, w - 1); y = np.clip(y, 0, h - 1); ok &= np.linalg.norm(tap(place[j], x, y)[..., :3] - a[..., :3], axis=-1) < .006; m.append((x, y))
        maps.append((ok & (blur(ok[..., None].astype(np.float32))[..., 0] > .98), m))
    out = [];
    for t in tags:
        pic = [blur(np.fromfile(root + f"{v}_{i}_{t}.rgba", np.uint8).reshape(h, w, 4)[..., :3].astype(np.float32)) for i in range(steps)]; worst = np.zeros((h, w), np.float32); n6 = []
        for i in range(1, steps - 1):
            ok, m = maps[i - 1]; e = np.abs(pic[i] - .5 * (tap(pic[i - 1], *m[0]) + tap(pic[i + 1], *m[1]))).mean(-1) * ok; worst = np.maximum(worst, e); n6.append((e > 5).sum())
        k = np.unravel_index(worst.argmax(), worst.shape); up = h - 1 - k[0] if flip or True else k[0]; out.append(f"{v:10} {t}  99.9%: {np.percentile(worst, 99.9):5.1f}  worst {worst.max():5.1f} at {k[1]},{up}  pixels above 5: mean {np.mean(n6):6.0f} most {max(n6):6d}"); np.save(root + f"{v}_{t}.npy", worst)
    return "\n".join(out)
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(view, dict.fromkeys(k[0] for k in vp)): print(r, flush=True)
