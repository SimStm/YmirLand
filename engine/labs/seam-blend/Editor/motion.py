"""motion.py <captures/motion> <tag> [...]: how much the colour of a point changes while the camera moves, inside the seams. Extra = with the effect minus without it."""
import sys, os, numpy as np
from PIL import Image
root = sys.argv[1]; srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, None) ** (1 / 2.4) - .055)
def tap(a, x, y):
    h, w = a.shape[:2]; x0 = np.clip(np.floor(x).astype(int), 0, w - 2); y0 = np.clip(np.floor(y).astype(int), 0, h - 2); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy
for tag in sys.argv[2:]:
    d = os.path.join(root, tag) + "/"; lines = open(d + "info.txt").read().split("\n"); w, h, steps = map(int, lines[0].split()); vp = {}
    for l in lines[1:]:
        if l: p = l.split(); vp[p[0], int(p[1])] = np.array(list(map(float, p[2:]))).reshape(4, 4)
    for v in dict.fromkeys(k[0] for k in vp):
        col = lambda i, on: srgb(np.clip(np.fromfile(d + f"{v}_{i}_{on}.half", np.float16).reshape(h, w, 4)[..., :3].astype(np.float32), 0, 1)).astype(np.float32)
        place = [np.fromfile(d + f"{v}_{i}_place.float", np.float32).reshape(h, w, 4) for i in range(steps)]; pic = {(i, on): col(i, on) for i in range(steps) for on in ("on", "off")}; ex = []; heat = None; area = 0
        for i in range(steps - 1):
            a = place[i]; clip = a[..., :3] @ vp[v, i + 1][:, :3].T + vp[v, i + 1][:, 3]; n = clip[..., :2] / np.maximum(clip[..., 3:], 1e-6); x = (n[..., 0] * .5 + .5) * w - .5; y = (n[..., 1] * .5 + .5) * h - .5
            if i == 0:   # which way up are the rows? the point must land on itself in its own frame
                c0 = a[..., :3] @ vp[v, 0][:, :3].T + vp[v, 0][:, 3]; n0 = c0[..., 1] / np.maximum(c0[..., 3], 1e-6); row = np.arange(h)[:, None]; good = a[..., 3] > 0; flip = np.abs((n0 * .5 + .5) * h - .5 - row)[good].mean() > np.abs((-n0 * .5 + .5) * h - .5 - row)[good].mean()
            if flip: y = h - 1 - y
            ok = (a[..., 3] > 0) & (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2); q = tap(place[i + 1], np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)); ok &= np.linalg.norm(q[..., :3] - a[..., :3], axis=-1) < .004
            seam = np.abs(pic[i, "on"] - pic[i, "off"]).max(-1) > .02; ok_s = ok & seam
            e = {on: np.abs(tap(pic[i + 1, on], np.clip(x, 0, w - 1), np.clip(y, 0, h - 1)) - pic[i, on]).mean(-1) for on in ("on", "off")}; diff = np.clip(e["on"] - e["off"], 0, 1); ex.append((e["on"][ok_s].mean() * 255, e["off"][ok_s].mean() * 255, np.percentile(diff[ok_s], 95) * 255)); area += seam.mean() / (steps - 1)
            if i == 0: heat = np.where(ok, diff, 0)
        m = np.mean(ex, 0); print(f"{tag:10} {v:6} seam {area*100:5.1f}% of screen   change with {m[0]:5.2f}  without {m[1]:5.2f}  extra {m[0]-m[1]:5.2f}  worst 5% {m[2]:5.1f}   (of 255)")
        up = slice(None, None, 1 if False else -1); base = pic[0, "on"][up]; g = np.repeat(base.mean(-1, keepdims=True), 3, -1) * .45; k = np.clip(heat[up] * 8, 0, 1)[..., None]; Image.fromarray((np.clip(g * (1 - k) + k * np.array([1, .25, .05]), 0, 1) * 255).astype(np.uint8)).save(d + v + "_heat.png")
        for on in ("on", "off"): Image.fromarray((np.clip(pic[0, on][up], 0, 1) * 255).astype(np.uint8)).save(d + v + "_" + on + ".png")
