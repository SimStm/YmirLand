"""The slow simulations on the graphics card, through WebGPU (wgpu: Vulkan, Metal or Direct3D 12).

Each function here does the same steps as its twin in ``erosion.py`` or ``simulation.py``, with the same random numbers,
and agrees with it within a small tolerance (tests/test_gpu.py). Without a card, without the library or after a failure,
``card()`` is None and the processor does the work.

Two things need another method than on the processor. Water is added up from the ridges to the sea there; here every cell
jumps to the cell twice as far down the river, over and over, so a river of any length takes a few rounds. The height of
a river bed depends on the cell below it; that rule has the form min(c, a + b x), and two of them in a row have the same
form, so the same jumps solve it.
"""
import math
import os
import threading

import numpy as np

SMALLEST = 257  # below this, sending the grid to the card takes longer than the work
_lock = threading.RLock()
_card = None
_tried = False
_why = ""
_off = None  # None follows YMIRLAND_GPU: "0" keeps the processor for everything

HEAD = """
struct P { n: u32, k: u32, i: u32, j: u32, a: f32, b: f32, c: f32, d: f32, e: f32, f: f32, g: f32, h: f32 }
@group(0) @binding(0) var<uniform> p: P;
const NONE = 0xffffffffu;
fn at(x: i32, y: i32) -> u32 { let m = i32(p.n) - 1; return u32(clamp(y, 0, m) * i32(p.n) + clamp(x, 0, m)); }
fn inside(x: i32, y: i32) -> bool { return x >= 0 && y >= 0 && x < i32(p.n) && y < i32(p.n); }
"""
MAIN = "@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) id: vec3<u32>) {\n if (id.x >= p.n || id.y >= p.n) { return; }\n let x = i32(id.x); let y = i32(id.y); let q = id.y * p.n + id.x;\n"
AROUND = "const DX = array<i32, 8>(-1, 0, 1, -1, 1, -1, 0, 1);\nconst DY = array<i32, 8>(-1, -1, -1, 0, 0, 1, 1, 1);\nconst SX = array<i32, 4>(0, 0, -1, 1);\nconst SY = array<i32, 4>(-1, 1, 0, 0);\n"
# np.gradient: central inside, one-sided on the border.
SLOPES = """
fn east(x: i32, y: i32) -> f32 { let m = i32(p.n) - 1; let l = max(x - 1, 0); let r = min(x + 1, m); return (top(at(r, y)) - top(at(l, y))) / f32(r - l); }
fn south(x: i32, y: i32) -> f32 { let m = i32(p.n) - 1; let l = max(y - 1, 0); let r = min(y + 1, m); return (top(at(x, r)) - top(at(x, l))) / f32(r - l); }
"""

# name: (buffers with their WGSL type, helpers, body). A buffer starts with "=" when the kernel writes to it.
F, U, A = "array<f32>", "array<u32>", "array<atomic<u32>>"
KERNELS = {
    "drain": ({"h": F, "w": F, "=o": F}, AROUND, """
        if (x == 0 || y == 0 || x == i32(p.n) - 1 || y == i32(p.n) - 1) {
          var low = 1e30;
          for (var k = 0; k < 8; k++) { if (inside(x + DX[k], y + DY[k])) { low = min(low, w[at(x + DX[k], y + DY[k])]); } }
          o[q] = max(h[q], min(w[q], low + 1e-6)); return;
        }
        var low = 1e30;
        for (var k = 0; k < 8; k++) { low = min(low, w[at(x + DX[k], y + DY[k])]); }
        o[q] = max(h[q], min(w[q], low + 1e-6));"""),
    # One receiver per cell, drawn among the lower neighbours. The chance is made here from a hash on large grids.
    "routes": ({"w": F, "dice": F, "=to": U, "=far": F}, AROUND + """
        fn mix32(v: u32) -> u32 { var a = v; a = (a ^ (a >> 16u)) * 0x7feb352du; a = (a ^ (a >> 15u)) * 0x846ca68bu; return a ^ (a >> 16u); }
        fn luck(q: u32, k: u32) -> f32 {
          if (p.k == 0u) { return dice[k * p.n * p.n + q]; }
          let r = mix32(mix32(q ^ (p.i * 0x9e3779b9u)) + k * 0x85ebca6bu + p.j);
          return log(-log((f32(r >> 8u) + 0.5) / 16777216.0)) + dice[0] * 0.0;
        }""", """
        var best = -1e30; var goal = NONE; var len = 1.0;
        for (var k = 0; k < 8; k++) {
          let u = x + DX[k]; let v = y + DY[k];
          if (!inside(u, v)) { continue; }
          let d = select(1.0, 1.4142135623730951, DX[k] * DY[k] != 0);
          let slope = (w[q] - w[at(u, v)]) / d;
          if (slope > 0.0) {
            let chance = p.a * log(slope) - luck(q, u32(k));
            if (chance > best) { best = chance; goal = at(u, v); len = d; }
          }
        }
        to[q] = goal; far[q] = len;"""),
    "ones": ({"=sum": U, "to": U, "=next": U}, "", "sum[q] = 1u; next[q] = to[q];"),
    "copy": ({"a": U, "=b": U}, "", "b[q] = a[q];"),
    "add": ({"before": U, "=sum": A, "jump": U}, "", "if (jump[q] != NONE) { atomicAdd(&sum[jump[q]], before[q]); }"),
    "leap": ({"jump": U, "=next": U}, "", "let j = jump[q]; if (j == NONE) { next[q] = NONE; } else { next[q] = jump[j]; }"),
    "any": ({"jump": U, "=found": A}, "", "if (jump[q] != NONE) { atomicStore(&found[0], 1u); }"),
    "tofloat": ({"a": U, "=b": F}, "", "b[q] = f32(a[q]);"),
    "blend": ({"a": F, "=b": F}, "", "b[q] = b[q] * p.a + a[q] * p.b;"),
    "sum": ({"a": F, "=b": F}, "", "b[q] = a[q] + b[q];"),
    "sumlog": ({"a": F, "=b": F}, "", "b[q] = b[q] + log(1.0 + a[q]);"),
    "less": ({"a": F, "b": F, "=c": F}, "", "c[q] = a[q] - b[q];"),
    "fill": ({"=a": F}, "", "a[q] = p.a;"),
    # The digging strength of a cell, as in incise() and carve().
    "digopen": ({"h": F, "area": F, "to": U, "far": F, "=gain": F}, "", """
        let n1 = f32(p.n) - 1.0; let r = select(to[q], q, to[q] == NONE);
        let slope = max(h[q] - h[r], 0.0) * n1 / far[q];
        gain[q] = p.a * pow(area[q] / (f32(p.n) * f32(p.n)), 0.337) * n1 / far[q] * pow(clamp((slope + 0.05) / 2.0, 0.02, 4.0), 0.305);"""),
    "digthreads": ({"force": F, "area": F, "far": F, "=gain": F}, "", """
        let wet = max((area[q] - p.b) / (f32(p.n) * f32(p.n)), 0.0);
        gain[q] = select(0.0, p.a * pow(wet, p.c), wet > 0.0) * (f32(p.n) - 1.0) / far[q] * force[q];"""),
    # bed = min(c, a + b * bed below): start with one cell, then join with the rule of the cell the jump ends at.
    "rule": ({"h": F, "gain": F, "to": U, "=r": "array<vec4<f32>>", "=next": U}, "", """
        next[q] = to[q];
        if (to[q] == NONE) { r[q] = vec4<f32>(h[q], 0.0, h[q], 0.0); }
        else { r[q] = vec4<f32>(h[q] / (1.0 + gain[q]), gain[q] / (1.0 + gain[q]), h[q], 0.0); }"""),
    "join": ({"r": "array<vec4<f32>>", "jump": U, "=o": "array<vec4<f32>>", "=next": U}, "", """
        let j = jump[q]; let m = r[q];
        if (j == NONE) { o[q] = m; next[q] = NONE; return; }
        let s = r[j];
        o[q] = vec4<f32>(m.x + m.y * s.x, m.y * s.y, min(m.z, m.x + m.y * s.z), 0.0);
        next[q] = jump[j];"""),
    "settledbed": ({"r": "array<vec4<f32>>", "=bed": F}, "", "bed[q] = min(r[q].z, r[q].x);"),
    # Share of its load that a cell keeps. Where the ground is a filled hollow the rule depends on the load itself.
    "keepopen": ({"bed": F, "old": F, "w": F, "to": U, "far": F, "area": F, "load": F, "=share": F}, "", """
        let n1 = f32(p.n) - 1.0; let r = select(to[q], q, to[q] == NONE);
        let slope = max(bed[q] - bed[r], 0.0) * n1 / far[q];
        let keep = min(p.a / max(area[q], 1.0) / (1.0 + 0.135 * slope), 0.9);
        let room = max(w[q] - old[q], 0.0) * 0.5;
        share[q] = select(1.0, max(keep, min(1.0, room / max(load[q], 1e-30))), to[q] != NONE);"""),
    "keepthreads": ({"bed": F, "old": F, "to": U, "far": F, "area": F, "load": F, "=share": F}, "", """
        let n1 = f32(p.n) - 1.0; let r = select(to[q], q, to[q] == NONE);
        let slope = max(bed[q] - bed[r], 0.0) * n1 / far[q];
        let calm = p.a * 0.5 / (1.0 + slope * 7.0) * min(1.0, area[q] / 12.0);
        let room = max(old[q] - bed[q], 0.0) + 0.004;
        share[q] = select(1.0, min(calm, room / max(load[q], 1e-30)), to[q] != NONE);"""),
    "cargo": ({"cut": F, "share": F, "to": U, "=s": F, "=part": F, "=next": U}, "", "s[q] = cut[q] + p.a; part[q] = 1.0 - share[q]; next[q] = to[q];"),
    # Sixty-four bits in two halves: a sum of millions of small loads, always in the same total whatever the order.
    "send": ({"s": F, "part": F, "jump": U, "=low": A, "=high": A}, "", """
        let j = jump[q]; if (j == NONE) { return; }
        let v = s[q] * part[q] * p.a; let whole = floor(v); let rest = u32((v - whole) * 4294967040.0);
        let was = atomicAdd(&low[j], rest);
        let carry = select(0u, 1u, was > NONE - rest);
        atomicAdd(&high[j], u32(whole) + carry);"""),
    "receive": ({"=low": A, "=high": A, "=s": F}, "", """
        let v = f32(atomicLoad(&high[q])) + f32(atomicLoad(&low[q])) / 4294967296.0;
        s[q] = s[q] + v / p.a; atomicStore(&low[q], 0u); atomicStore(&high[q], 0u);"""),
    "leappart": ({"part": F, "jump": U, "=parts": F, "=next": U}, "", """
        let j = jump[q]; if (j == NONE) { parts[q] = part[q]; next[q] = NONE; return; }
        parts[q] = part[q] * part[j]; next[q] = jump[j];"""),
    "drop": ({"s": F, "share": F, "to": U, "=rest": F}, "", "rest[q] = select(s[q] * share[q], 0.0, to[q] == NONE);"),
    "edges": ({"a": F, "=b": F}, "", "let m = i32(p.n) - 2; b[q] = a[at(clamp(x, 1, m), clamp(y, 1, m))];"),
    "blurx": ({"a": F, "=b": F}, "", """
        var v = 0.0; var t = 0.0;
        for (var k = -4; k <= 4; k++) { let g = exp(-0.5 * f32(k * k) / (p.a * p.a)); v += g * a[at(x + k, y)]; t += g; }
        b[q] = v / t;"""),
    "blury": ({"a": F, "=b": F}, "", """
        var v = 0.0; var t = 0.0;
        for (var k = -4; k <= 4; k++) { let g = exp(-0.5 * f32(k * k) / (p.a * p.a)); v += g * a[at(x, y + k)]; t += g; }
        b[q] = v / t;"""),
    "relax": ({"h": F, "=o": F}, AROUND, """
        var v = h[q];
        for (var k = 0; k < 4; k++) { if (inside(x + SX[k], y + SY[k])) { let d = h[q] - h[at(x + SX[k], y + SY[k])]; v -= sign(d) * max(abs(d) - p.a, 0.0) * p.b; } }
        o[q] = v;"""),
    "relaxmask": ({"h": F, "=o": F, "m": F}, AROUND, """
        var v = h[q];
        for (var k = 0; k < 4; k++) { if (inside(x + SX[k], y + SY[k])) { let i = at(x + SX[k], y + SY[k]); let d = h[q] - h[i]; v -= sign(d) * max(abs(d) - p.a, 0.0) * p.b * min(m[q], m[i]); } }
        o[q] = v;"""),
    # Shallow water: a quarter of the donor's volume at most crosses each side, and what floats in it goes along.
    "rain": ({"r": F, "=water": F}, "", "water[q] = water[q] + p.a * r[q];"),
    "pour": ({"g": F, "w": F, "s": F, "=w2": F, "=s2": F, "=moved": F}, AROUND, """
        var v = w[q]; var c = s[q]; var m = 0.0; let mine = s[q] / max(w[q], 1e-12);
        for (var k = 0; k < 4; k++) {
          if (!inside(x + SX[k], y + SY[k])) { continue; }
          let i = at(x + SX[k], y + SY[k]);
          let f = clamp((g[q] + w[q] - g[i] - w[i]) * p.a, -0.25 * w[i], 0.25 * w[q]);
          v -= f; m += max(f, 0.0);
          c -= f * select(s[i] / max(w[i], 1e-12), mine, f > 0.0);
        }
        w2[q] = v; s2[q] = c; moved[q] = m;"""),
    "pickup": ({"moved": F, "=g": F, "=w": F, "=s": F, "=flow": F}, "", """
        let e = (p.a * moved[q] - s[q]) * 0.32 * p.c;
        flow[q] = flow[q] + moved[q]; g[q] = g[q] - e; s[q] = s[q] + e; w[q] = w[q] * (1.0 - p.b);"""),
    "tally": ({"moved": F, "s": F, "=wear": F, "=laid": F}, "", """
        let e = (p.a * moved[q] - s[q]) * 0.32;
        wear[q] = wear[q] + max(e, 0.0); laid[q] = laid[q] + max(-e, 0.0);"""),
    # Loose material (l) over firm ground (g); p.c = 1 measures the slope in its own direction, 0 along each axis.
    "slump": ({"g": F, "l": F, "=o": F}, AROUND + "fn top(q: u32) -> f32 { return g[q] + l[q]; }\n" + SLOPES, """
        var v = l[q]; let e = east(x, y); let s = south(x, y);
        for (var k = 0; k < 4; k++) {
          let u = x + SX[k]; let w = y + SY[k];
          if (!inside(u, w)) { continue; }
          let i = at(u, w); let d = top(q) - top(i);
          var go = 0.0;
          if (p.c > 0.5) {
            let side = select((s + south(u, w)) * 0.5, (e + east(u, w)) * 0.5, SX[k] == 0);
            go = d * max(1.0 - p.a / (sqrt(d * d + side * side) + 1e-12), 0.0) * p.b;
          } else { go = sign(d) * max(abs(d) - p.a, 0.0) * p.b; }
          v -= clamp(go, -0.24 * l[i], 0.24 * l[q]);
        }
        o[q] = v;"""),
    "slip": ({"h": F, "=o": F}, AROUND + "fn top(q: u32) -> f32 { return h[q]; }\n" + SLOPES, """
        var v = h[q]; let e = east(x, y); let s = south(x, y);
        for (var k = 0; k < 4; k++) {
          let u = x + SX[k]; let w = y + SY[k];
          if (!inside(u, w)) { continue; }
          let d = h[q] - h[at(u, w)];
          let side = select((s + south(u, w)) * 0.5, (e + east(u, w)) * 0.5, SX[k] == 0);
          v -= d * max(1.0 - p.a / (sqrt(d * d + side * side) + 1e-12), 0.0) * 0.22;
        }
        o[q] = v;"""),
}


class Card:
    def __init__(self):
        import wgpu
        self.wgpu = wgpu
        adapter = wgpu.gpu.request_adapter_sync(power_preference="high-performance")
        if adapter is None or adapter.info.get("adapter_type") == "CPU":
            raise RuntimeError("no graphics card")
        limits = {k: adapter.limits[k] for k in ("max-storage-buffer-binding-size", "max-buffer-size", "max-storage-buffers-per-shader-stage")}
        limits["max-storage-buffers-per-shader-stage"] = min(16, limits["max-storage-buffers-per-shader-stage"])
        self.device = adapter.request_device_sync(required_limits=limits)
        self.name = adapter.info.get("device") or adapter.summary
        self.largest = min(limits["max-storage-buffer-binding-size"], limits["max-buffer-size"])
        self.pipelines, self.free, self.steps, self.kept = {}, {}, [], []

    # ---- buffers --------------------------------------------------------------------------------------------------------
    def room(self, bytes_):
        pool = self.free.get(bytes_)
        if pool:
            return pool.pop()
        use = self.wgpu.BufferUsage
        return self.device.create_buffer(size=bytes_, usage=use.STORAGE | use.COPY_SRC | use.COPY_DST)

    def grid(self, n, wide=1):
        return self.room(4*n*n*wide)

    def give(self, *buffers):
        for b in buffers:
            self.free.setdefault(b.size, []).append(b)

    def send(self, field, kind=np.float32):
        field = np.ascontiguousarray(field, kind)
        b = self.room(field.nbytes)
        self.flush()  # what still waits may read the buffer's old content
        self.device.queue.write_buffer(b, 0, field)
        return b

    def fetch(self, buffer, n, kind=np.float32):
        self.flush()
        return np.frombuffer(self.device.queue.read_buffer(buffer, 0, 4*n*n), kind).reshape(n, n).copy()

    def forget(self):
        """Give the memory back to the other programs."""
        for pool in self.free.values():
            for b in pool:
                b.destroy()
        self.free = {}

    # ---- kernels --------------------------------------------------------------------------------------------------------
    def pipeline(self, name):
        if name not in self.pipelines:
            buffers, helpers, body = KERNELS[name]
            names = "".join(f"@group(0) @binding({i+1}) var<storage, {'read_write' if k[0] == '=' else 'read'}> {k.strip('=')}: {t};\n"
                            for i, (k, t) in enumerate(buffers.items()))
            module = self.device.create_shader_module(code=HEAD+names+helpers+MAIN+body+"\n}")
            self.pipelines[name] = self.device.create_compute_pipeline(layout="auto", compute={"module": module, "entry_point": "main"})
        return self.pipelines[name]

    def run(self, name, n, *buffers, k=0, i=0, j=0, **numbers):
        line = self.pipeline(name)
        values = np.zeros(12, np.float32)
        values[:4].view(np.uint32)[:] = n, k, i, j & 0xffffffff
        for key, v in numbers.items():
            values[4+"abcdefgh".index(key)] = v
        uniform = self.device.create_buffer_with_data(data=values, usage=self.wgpu.BufferUsage.UNIFORM)
        group = self.device.create_bind_group(layout=line.get_bind_group_layout(0), entries=[
            {"binding": b, "resource": {"buffer": x, "offset": 0, "size": x.size}} for b, x in enumerate((uniform, *buffers))])
        self.steps.append((line, group, -(-n//8)))
        # Short batches: the screen stays alive, and the system does not take the work for a hung program.
        self.weight = getattr(self, "weight", 0)+n*n
        if self.weight > 4e8:
            self.flush()

    def flush(self):
        if not self.steps:
            return
        encoder = self.device.create_command_encoder()
        work = encoder.begin_compute_pass()
        for line, group, many in self.steps:
            work.set_pipeline(line)
            work.set_bind_group(0, group)
            work.dispatch_workgroups(many, many)
        work.end()
        self.device.queue.submit([encoder.finish()])
        self.steps, self.weight = [], 0

    def twice(self, name, n, field, rounds, *before, **numbers):
        """Run a kernel over its own result. Takes ``field`` and returns the last one."""
        other = self.grid(n)
        for _ in range(rounds):
            self.run(name, n, *before, field, other, **numbers)
            field, other = other, field
        self.give(other)
        return field

    # ---- rivers ---------------------------------------------------------------------------------------------------------
    def leaps(self, n, step, jump):
        """Call ``step`` until no cell has anywhere left to jump. ``jump`` tells the current jumps."""
        for _ in range(math.ceil(math.log2(n))+1):
            step()
        found = self.room(256)
        while True:
            self.flush()
            self.device.queue.write_buffer(found, 0, np.zeros(1, np.uint32))
            self.run("any", n, jump(), found)
            self.flush()
            if not np.frombuffer(self.device.queue.read_buffer(found, 0, 4), np.uint32)[0]:
                break
            step()
        self.give(found)

    def water(self, n, to):
        """Cells upstream of each one, itself included."""
        total, before, jump, following = (self.grid(n) for _ in range(4))
        self.run("ones", n, total, to, jump)

        def step():
            nonlocal jump, following
            self.run("copy", n, total, before)
            self.run("add", n, before, total, jump)
            self.run("leap", n, jump, following)
            jump, following = following, jump
        self.leaps(n, step, lambda: jump)
        self.run("tofloat", n, total, before)
        self.give(total, jump, following)
        return before

    def dig(self, n, h, gain, to):
        """The new bed: every cell moves towards the one it flows to."""
        rule, other = self.grid(n, 4), self.grid(n, 4)
        jump, following = self.grid(n), self.grid(n)
        self.run("rule", n, h, gain, to, rule, jump)

        def step():
            nonlocal rule, other, jump, following
            self.run("join", n, rule, jump, other, following)
            rule, other, jump, following = other, rule, following, jump
        self.leaps(n, step, lambda: jump)
        bed = self.grid(n)
        self.run("settledbed", n, rule, bed)
        self.give(rule, other, jump, following)
        return bed

    def carry(self, n, cut, share, to, feed, total):
        """What passes through each cell when every cell keeps its share of what arrives."""
        load, part, parts, jump, following, low, high = (self.grid(n) for _ in range(7))
        self.run("cargo", n, cut, share, to, load, part, jump, a=feed)
        self.run("fill", n, low)
        self.run("fill", n, high)
        scale = 2**24/max(total, 1e-20)

        def step():
            nonlocal part, parts, jump, following
            self.run("send", n, load, part, jump, low, high, a=scale)
            self.run("receive", n, low, high, load, a=scale)
            self.run("leappart", n, part, jump, parts, following)
            part, parts, jump, following = parts, part, following, jump
        self.leaps(n, step, lambda: jump)
        self.give(part, parts, jump, following, low, high)
        return load

    def follow(self, n, h, w, steep, sweeps, rng, step):
        w = self.twice("drain", n, w, sweeps, h)
        to, far = self.grid(n), self.grid(n)
        if n <= 2049:
            dice = np.empty((8, n, n), np.float32)
            for k in range(8):
                rng.standard_exponential(dtype=np.float32, out=dice[k])
            np.log(np.maximum(dice, 1e-38, out=dice), out=dice)
            dice = self.send(dice)
            self.run("routes", n, w, dice, to, far, a=steep)
        else:
            dice = self.room(256)
            self.run("routes", n, w, dice, to, far, a=steep, k=1, i=step+1, j=int(rng.integers(2**32)))
        self.give(dice)
        return w, to, far

    def settle_load(self, n, name, bed, old, w, to, far, area, cut, feed, keep, cells):
        """The share a hollow keeps depends on the load, and the load on the shares: three rounds agree."""
        load, share = self.grid(n), self.grid(n)
        self.run("fill", n, load, a=1e30)
        total = cells*(1+feed)
        for _ in range(4):
            before = (bed, old, w, to, far, area, load) if w is not None else (bed, old, to, far, area, load)
            self.run(name, n, *before, share, a=keep)
            self.give(load)
            load = self.carry(n, cut, share, to, feed, total)
        rest = self.grid(n)
        self.run("drop", n, load, share, to, rest)
        self.give(load, share)
        return rest

    def incise(self, h, start, steps, k, limit, rate, rng):
        n = len(h)
        h, start = self.send(h), self.send(edged(h, start))
        flow, wear, laid = (self.grid(n) for _ in range(3))
        for b in (flow, wear, laid):
            self.run("fill", n, b)
        area = None
        for step in range(steps):
            start, to, far = self.follow(n, h, start, 5, 30 if step == 0 else 8, rng, step)
            now = self.water(n, to)
            if area is None:
                area = self.grid(n)
                self.run("copy", n, now, area)
            else:
                self.run("blend", n, now, area, a=.6, b=.4)
            gain = self.grid(n)
            self.run("digopen", n, h, area, to, far, gain, a=k["cut"]/steps)
            bed = self.dig(n, h, gain, to)
            cut = gain
            self.run("less", n, h, bed, cut)
            rest = self.settle_load(n, "keepopen", bed, h, start, to, far, now, cut, k["feed"]/steps, k["settle"], n*n)
            other = self.grid(n)
            self.run("edges", n, rest, other)
            self.run("blurx", n, other, rest, a=2)
            self.run("blury", n, rest, other, a=2)
            self.run("sumlog", n, now, flow)
            self.run("sum", n, cut, wear)
            self.run("sum", n, other, laid)
            self.run("sum", n, other, bed)
            self.give(h, other, rest, cut, now, to, far)
            h = self.twice("relax", n, bed, 2, a=limit/(n-1), b=rate)
        out = [self.fetch(b, n) for b in (h, flow, wear, laid)]
        self.give(h, start, flow, wear, laid, area)
        return out[0], out[1].ravel()/steps, out[2].ravel(), out[3].ravel()

    def carve(self, h, start, steps, s, strength, rng, force, power, limit, spring):
        n = len(h)
        h, start, force = self.send(h), self.send(edged(h, start)), self.send(force)
        flow, wear, laid = (self.grid(n) for _ in range(3))
        for b in (flow, wear, laid):
            self.run("fill", n, b)
        for step in range(steps):
            start, to, far = self.follow(n, h, start, 2.5 if n < 200 else 4, 24 if step == 0 else 6, rng, step)
            area, gain = self.water(n, to), self.grid(n)
            self.run("digthreads", n, force, area, far, gain, a=strength/steps, b=spring, c=power)
            bed = self.dig(n, h, gain, to)
            cut = gain
            self.run("less", n, h, bed, cut)
            if s["deposit"]:
                rest = self.settle_load(n, "keepthreads", bed, h, None, to, far, area, cut, 0, s["deposit"]/100, n*n)
                self.run("sum", n, rest, laid)
                self.run("sum", n, rest, bed)
                self.give(rest)
            self.run("sumlog", n, area, flow)
            self.run("sum", n, cut, wear)
            self.give(h, cut, area, to, far)
            h = self.twice("relax", n, bed, 1+s["softness"]//34, a=limit, b=(.1+.12*s["softness"]/100)*min(1, strength*3))
        out = [self.fetch(b, n) for b in (h, flow, wear, laid)]
        self.give(h, start, force, flow, wear, laid)
        return out[0], out[1].ravel()/steps, out[2].ravel(), out[3].ravel()

    # ---- slopes ---------------------------------------------------------------------------------------------------------
    def slip(self, h, limit, rounds):
        n = len(h)
        b = self.twice("slip", n, self.send(h), rounds, a=limit)
        out = self.fetch(b, n)
        self.give(b)
        return out

    def relax(self, h, limit, rate, rounds, mask=None):
        """``mask`` slows the slide between two cells to the lower of their values."""
        n = len(h)
        # Heights in metres keep their precision when they are counted from the middle of the range.
        middle = (float(h.min())+float(h.max()))/2
        field = self.send(h-middle)
        if mask is None:
            field = self.twice("relax", n, field, rounds, a=limit, b=rate)
        else:
            m, other = self.send(mask), self.grid(n)
            for _ in range(rounds):
                self.run("relaxmask", n, field, other, m, a=limit, b=rate)
                field, other = other, field
            self.give(m, other)
        out = self.fetch(field, n)
        self.give(field)
        return out+np.float32(middle)

    def hydro(self, state, rain, steps, erosion, evaporation, activity):
        n = len(state[0])
        middle = (float(state[0].min())+float(state[0].max()))/2
        ground, water, sediment, flow = (self.send(f) for f in (state[0]-middle, *state[1:4]))
        fall = self.send(np.broadcast_to(np.asarray(rain, np.float32), (n, n)))
        w2, s2, moved = (self.grid(n) for _ in range(3))
        tally = [self.send(activity[k]) for k in ("wear", "deposits")] if activity is not None and erosion else []
        for _ in range(steps):
            self.run("rain", n, fall, water, a=1)
            self.run("pour", n, ground, water, sediment, w2, s2, moved, a=.22)
            water, w2, sediment, s2 = w2, water, s2, sediment
            if tally:
                self.run("tally", n, moved, sediment, *tally, a=erosion)
            self.run("pickup", n, moved, ground, water, sediment, flow, a=erosion, b=evaporation, c=1 if erosion else 0)
        out = [self.fetch(b, n) for b in (ground, water, sediment, flow)]
        out[0] += np.float32(middle)
        for k, b in zip(("wear", "deposits"), tally):
            activity[k][:] = self.fetch(b, n)
        self.give(ground, water, sediment, flow, fall, w2, s2, moved, *tally)
        return out

    def slump(self, ground, loose, limit, rounds, rate, own=True):
        n = len(ground)
        g = self.send(ground)
        b = self.twice("slump", n, self.send(loose), rounds, g, a=limit, b=rate, c=1. if own else 0.)
        out = self.fetch(b, n)
        self.give(b, g)
        return out


def edged(h, start):
    w = np.maximum(h, start)
    w[0], w[-1], w[:, 0], w[:, -1] = h[0], h[-1], h[:, 0], h[:, -1]
    return w


# ---- one card for the whole program --------------------------------------------------------------------------------------
def off():
    return os.environ.get("YMIRLAND_GPU", "").strip() == "0" if _off is None else _off


def enable(on):
    """For this process and the export processes it starts."""
    os.environ["YMIRLAND_GPU"] = "1" if on else "0"
    from . import memo
    memo.clear()


def card(size=None, wide=1):
    """The graphics card, or None. ``size`` is the side of the grid, ``wide`` the numbers per cell in its largest buffer."""
    global _card, _tried, _why
    if off() or (size is not None and size < SMALLEST):
        return None
    with _lock:
        if not _tried:
            _tried = True
            try:
                _card = Card()
            except Exception as e:  # no library, no driver, or a card that cannot compute
                _card, _why = None, str(e).strip().split("\n")[0][:200]
        if _card and size and 4*wide*size*size > _card.largest:
            return None
        return _card


def attempt(size, work, wide=1, rng=None):
    """``work(card)``, or None when the card cannot do it: the caller then goes on with the processor, ``rng`` as it was."""
    global _card, _why
    with _lock:
        c = card(size, wide)
        if c is None:
            return None
        dice = rng.bit_generator.state if rng is not None else None
        try:
            result = work(c)
            if size > 2049:
                c.forget()
            return result
        except Exception as e:
            # Out of memory, or a driver that gave up: this session goes on without it, and Preferences says why.
            _card, _why = None, str(e).strip().split("\n")[0][:200]
            if rng is not None:
                rng.bit_generator.state = dice
            return None


def status():
    c = card()
    return {"enabled": not off(), "available": c is not None, "name": c.name if c else None, "reason": "" if c or off() else _why}
