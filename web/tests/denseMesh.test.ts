import assert from "node:assert/strict";
import { test } from "node:test";
import { PATCH, choose, patchGeometry, pyramid, reach } from "../src/denseMesh.ts";
import { coarser, heightAt, reliefOfResult } from "../src/relief.ts";

const side = 513;
const heights = Float32Array.from({ length: side * side }, (_, i) => 900 * Math.sin((i % side) * 0.03) * Math.cos(Math.floor(i / side) * 0.021));
const levels = pyramid({ side, heights });
const METRES = 8;

test("patches cover the whole grid once, at any distance", () => {
  for (const eye of [{ x: 40, y: 10, z: 70 }, { x: 256, y: 900, z: 256 }, { x: -3000, y: 400, z: 9000 }]) {
    const { list, count } = choose(levels, eye, METRES, 4);
    const seen = new Uint8Array(64);
    for (let k = 0; k < count; k++) {
      const [x, y, step] = list.slice(3 * k, 3 * k + 3);
      for (let j = 0; j < step; j++) for (let i = 0; i < step; i++) seen[(y / PATCH + j) * 8 + x / PATCH + i]++;
    }
    assert.ok(seen.every((v) => v === 1));
  }
  assert.equal(choose(levels, { x: 0, y: 0, z: 0 }, METRES, 1e6).count, 64);
  assert.equal(choose(levels, { x: 1e6, y: 0, z: 0 }, METRES, 4).count, 1);
});

test("next to a coarser patch every vertex has already slid onto it, so there are no cracks", () => {
  const big = 2049;
  const wide = pyramid({ side: big, heights: Float32Array.from({ length: big * big }, (_, i) => 300 * Math.sin((i % big) * 0.01)) });
  let borders = 0;
  for (const [ex, ez] of [[1000, 1000], [130, 1900], [700, 20]]) {
    const { list, count } = choose(wide, { x: ex, y: 40, z: ez }, METRES, 4);
    const level = new Float32Array(32 * 32);
    for (let k = 0; k < count; k++) for (let j = 0; j < list[3 * k + 2]; j++) for (let i = 0; i < list[3 * k + 2]; i++) level[(list[3 * k + 1] / PATCH + j) * 32 + list[3 * k] / PATCH + i] = list[3 * k + 2];
    for (let j = 0; j < 32; j++)
      for (let i = 0; i < 31; i++) {
        const [a, b] = [level[j * 32 + i], level[j * 32 + i + 1]];
        if (a === b) continue;
        borders++;
        assert.equal(Math.max(a, b), 2 * Math.min(a, b));
        const away = Math.hypot((i + 1) * PATCH - ex, Math.max(0, j * PATCH - ez, ez - (j + 1) * PATCH));
        assert.ok(away >= 0.94 * reach(Math.log2(Math.min(a, b)), 4) - 40);
      }
  }
  assert.ok(borders > 10);
});

test("the shared patch faces up", () => {
  const g = patchGeometry(4);
  const at = g.getAttribute("position");
  const [a, b, c] = [0, 1, 2].map((k) => g.getIndex()!.getX(k));
  const cross = (at.getZ(b) - at.getZ(a)) * (at.getX(c) - at.getX(a)) - (at.getX(b) - at.getX(a)) * (at.getZ(c) - at.getZ(a));
  assert.ok(cross > 0);
  assert.equal(g.getIndex()!.count, PATCH * PATCH * 6);
});

test("16-bit heights come back within one step, and coarser grids keep the samples", () => {
  const levels16 = Uint16Array.from({ length: 9 }, (_, i) => i * 8191);
  const data = { side: 3, data: Buffer.from(levels16.buffer).toString("base64") };
  const r = reliefOfResult({ preview: [], heights: data, min_m: -100, max_m: 1210.7 } as unknown as Parameters<typeof reliefOfResult>[0]);
  assert.ok(Math.abs(r.heights[8] - (-100 + (8 * 8191 * 1310.7) / 65535)) < 0.01);
  assert.ok(Math.abs(heightAt(r, 0.5, 0.5) - r.heights[4]) < 1e-3);
  assert.ok(Math.abs(heightAt(r, 0.25, 0) - (r.heights[0] + r.heights[1]) / 2) < 1e-3);
  const small = coarser({ side, heights }, 257);
  assert.equal(small.side, 257);
  assert.equal(small.heights[257 + 3], heights[2 * side + 6]);
});
