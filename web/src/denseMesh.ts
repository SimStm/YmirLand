// A dense relief drawn as square patches that share one small grid: near patches use every sample, far ones every 2nd,
// 4th... The heights stay in a texture, so a 2049 or 4097 grid needs no vertex list. Pure selection, plus the shader.
import * as THREE from "three";
import type { Relief } from "./relief";

export const PATCH = 64;

export interface Patches {
  /** x, y (in samples) and step of each patch */
  list: Float32Array;
  count: number;
}
interface Bounds {
  low: Float32Array;
  high: Float32Array;
  across: number;
}

/** Lowest and highest height of every patch, from the finest level to the single patch that covers all. */
export function pyramid({ side, heights }: Relief): Bounds[] {
  if ((side - 1) % PATCH || side <= PATCH) throw new RangeError("Invalid dense grid");
  const across = (side - 1) / PATCH;
  const first: Bounds = { low: new Float32Array(across * across), high: new Float32Array(across * across), across };
  for (let j = 0; j < across; j++)
    for (let i = 0; i < across; i++) {
      let low = Infinity;
      let high = -Infinity;
      for (let y = j * PATCH; y <= (j + 1) * PATCH; y++)
        for (let k = y * side + i * PATCH, end = k + PATCH; k <= end; k++) {
          const h = heights[k];
          if (h < low) low = h;
          if (h > high) high = h;
        }
      first.low[j * across + i] = low;
      first.high[j * across + i] = high;
    }
  const levels = [first];
  while (levels.at(-1)!.across % 2 === 0) {
    const below = levels.at(-1)!;
    const n = below.across / 2;
    const up: Bounds = { low: new Float32Array(n * n), high: new Float32Array(n * n), across: n };
    for (let j = 0; j < n; j++)
      for (let i = 0; i < n; i++) {
        const four = [0, 1, below.across, below.across + 1].map((k) => (2 * j) * below.across + 2 * i + k);
        up.low[j * n + i] = Math.min(...four.map((k) => below.low[k]));
        up.high[j * n + i] = Math.max(...four.map((k) => below.high[k]));
      }
    levels.push(up);
  }
  return levels;
}

/** Distance (in samples) up to which a level is used. Each level reaches twice as far, so neighbours differ by one. */
export const reach = (level: number, detail: number) => detail * PATCH * 2 ** level;

/** Patches for an eye at (x, y, z): x and z in samples, y in samples too (`metres` per sample turns heights into them).
 * `detail` is how far the finest level goes, in patches; Infinity keeps every sample everywhere. */
export function choose(levels: Bounds[], eye: { x: number; y: number; z: number }, metres: number, detail: number): Patches {
  const out: number[] = [];
  const visit = (level: number, i: number, j: number) => {
    const size = PATCH * 2 ** level;
    const b = levels[level];
    const k = j * b.across + i;
    const dx = Math.max(0, i * size - eye.x, eye.x - (i + 1) * size);
    const dz = Math.max(0, j * size - eye.z, eye.z - (j + 1) * size);
    const dy = Math.max(0, b.low[k] / metres - eye.y, eye.y - b.high[k] / metres);
    if (level && Math.hypot(dx, dy, dz) < reach(level - 1, detail)) {
      for (const [a, c] of [[0, 0], [1, 0], [0, 1], [1, 1]]) visit(level - 1, 2 * i + a, 2 * j + c);
      return;
    }
    out.push(i * size, j * size, 2 ** level);
  };
  const top = levels.length - 1;
  for (let j = 0; j < levels[top].across; j++) for (let i = 0; i < levels[top].across; i++) visit(top, i, j);
  return { list: new Float32Array(out), count: out.length / 3 };
}

export interface DenseUniforms {
  denseHeights: { value: THREE.DataTexture | null };
  /** samples on a side, scene units per sample, scene units per metre of height, base height in metres */
  denseGrid: { value: THREE.Vector4 };
  /** the eye in samples, and the reach of the finest level */
  denseEye: { value: THREE.Vector4 };
}
export const denseUniforms = (): DenseUniforms => ({
  denseHeights: { value: null },
  denseGrid: { value: new THREE.Vector4(1, 1, 1, 0) },
  denseEye: { value: new THREE.Vector4() },
});

const HEAD = `
#ifdef DENSE
attribute vec3 patchAt;
uniform highp sampler2D denseHeights;
uniform vec4 denseGrid;
uniform vec4 denseEye;
float denseHeight(vec2 p) {
  p = clamp(p, vec2(0.0), vec2(denseGrid.x - 1.0));
  ivec2 a = ivec2(floor(p));
  ivec2 b = min(a + 1, ivec2(int(denseGrid.x) - 1));
  vec2 f = p - vec2(a);
  float h = mix(mix(texelFetch(denseHeights, a, 0).r, texelFetch(denseHeights, ivec2(b.x, a.y), 0).r, f.x),
                mix(texelFetch(denseHeights, ivec2(a.x, b.y), 0).r, texelFetch(denseHeights, b, 0).r, f.x), f.y);
  return (h - denseGrid.w) * denseGrid.z;
}
#endif
`;
// Before a patch hands over to a coarser one, its odd vertices slide onto their even neighbours: no cracks, no pops.
const PLACE = `
#ifdef DENSE
  vec2 denseCell = position.xz;
  vec2 denseAt = patchAt.xy + denseCell * patchAt.z;
  float denseUp = denseHeight(denseAt);
  float denseFar = distance(vec3(denseAt.x, denseUp / denseGrid.y, denseAt.y), denseEye.xyz);
  float denseMorph = clamp((denseFar / (denseEye.w * patchAt.z) - 0.72) / 0.22, 0.0, 1.0);
  denseAt = patchAt.xy + (denseCell - mod(denseCell, 2.0) * denseMorph) * patchAt.z;
  denseUp = denseHeight(denseAt);
  vec2 denseUv = vec2(denseAt.x, denseGrid.x - 1.0 - denseAt.y) / (denseGrid.x - 1.0);
#endif
`;

/** Makes a built-in material read the dense grid when it has the DENSE define. */
export function patchVertex(shader: { vertexShader: string; uniforms: Record<string, THREE.IUniform> }, uniforms: DenseUniforms) {
  Object.assign(shader.uniforms, uniforms);
  shader.vertexShader = shader.vertexShader
    .replace("#include <common>", `#include <common>\n${HEAD}`)
    .replace("#include <uv_vertex>", `${PLACE}\n#ifdef DENSE\n#define uv denseUv\n#endif\n#include <uv_vertex>\n#ifdef DENSE\n#undef uv\n#endif`)
    .replace(
      "#include <beginnormal_vertex>",
      `#include <beginnormal_vertex>
#ifdef DENSE
  objectNormal = normalize(vec3(denseHeight(denseAt - vec2(1.0, 0.0)) - denseHeight(denseAt + vec2(1.0, 0.0)), 2.0 * denseGrid.y,
                                denseHeight(denseAt - vec2(0.0, 1.0)) - denseHeight(denseAt + vec2(0.0, 1.0))));
#endif`,
    )
    .replace(
      "#include <begin_vertex>",
      `#include <begin_vertex>
#ifdef DENSE
  vec2 denseHalf = vec2(denseGrid.x - 1.0) * 0.5;
  transformed = vec3((denseAt.x - denseHalf.x) * denseGrid.y, denseUp, (denseAt.y - denseHalf.y) * denseGrid.y);
#endif`,
    );
}

/** The one grid every patch uses, with room for `most` patches. */
export function patchGeometry(most: number) {
  const g = new THREE.InstancedBufferGeometry();
  const n = PATCH + 1;
  const at = new Float32Array(n * n * 3);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) at.set([x, 0, y], (y * n + x) * 3);
  const index: number[] = [];
  for (let y = 0; y < PATCH; y++)
    for (let x = 0; x < PATCH; x++) {
      const a = y * n + x;
      index.push(a, a + n, a + 1, a + 1, a + n, a + n + 1);
    }
  g.setAttribute("position", new THREE.BufferAttribute(at, 3));
  g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(n * n * 3).fill(0).map((_, i) => (i % 3 === 1 ? 1 : 0)), 3));
  g.setAttribute("uv", new THREE.BufferAttribute(new Float32Array(n * n * 2), 2));
  g.setIndex(index);
  const list = new THREE.InstancedBufferAttribute(new Float32Array(most * 3), 3);
  list.setUsage(THREE.DynamicDrawUsage);
  g.setAttribute("patchAt", list);
  g.instanceCount = 0;
  return g;
}

export function heightTexture({ side, heights }: Relief) {
  const texture = new THREE.DataTexture(heights as Float32Array<ArrayBuffer>, side, side, THREE.RedFormat, THREE.FloatType);
  texture.needsUpdate = true;
  return texture;
}
