// Small pure helpers of the views: scale, pictures, mask colours, saved cameras.
import type { Result } from "./evaluate";
import { coarser, reliefOfResult } from "./relief";

export interface Pose {
  /** camera from its target, in radii of the relief */
  offset: [number, number, number];
  /** target from the middle of the relief */
  pan: [number, number, number];
}

/** Longest horizontal side of the terrain in metres: the same width the export and Unity use. */
export function spanMetres(data: Pick<Result, "metadata">, width: number) {
  const meta = data.metadata;
  if (!meta) return Math.max(1, width);
  const box = meta.requested_bbox_4326;
  const lat = box ? (box[0] + box[2]) / 2 : 0;
  return (Math.max(meta.width, meta.height) * 156543.03392 * Math.cos((lat * Math.PI) / 180)) / 2 ** meta.zoom;
}
/** The preview plane is 2 units on its longest side, so heights use the same metres per unit as the ground (1:1). */
export const metresPerUnit = (data: Pick<Result, "metadata">, width: number) => spanMetres(data, width) / 2;

/** Area photos are JPEG, everything else PNG; a data URL stays as it is. */
export const imageUrl = (s: string) => (s.startsWith("data:") || s.startsWith("blob:") ? s : (s.startsWith("/9j/") ? "data:image/jpeg;base64," : "data:image/png;base64,") + s);
export const jsonUrl = (o: unknown) => "data:application/json;charset=utf-8," + encodeURIComponent(JSON.stringify(o));

/** Colours a mask can be shown in: stops from 0 to 1. */
export const MASK_COLOURS = {
  grey: ["#000000", "#ffffff"],
  heat: ["#0b0726", "#6a1a6e", "#d1453f", "#f9a529", "#fbf7b0"],
  water: ["#0b1220", "#12507d", "#2fa4c8", "#d6f7ff"],
  signal: ["#2b3036", "#7b2a2a", "#ff4d3d"],
} as const;
export type MaskColour = keyof typeof MASK_COLOURS;

export function gradient(stops: readonly string[]): Uint8ClampedArray {
  const rgb = stops.map((s) => [1, 3, 5].map((i) => parseInt(s.slice(i, i + 2), 16)));
  const out = new Uint8ClampedArray(768);
  for (let i = 0; i < 256; i++) {
    const at = (i / 255) * (rgb.length - 1);
    const k = Math.min(rgb.length - 2, Math.floor(at));
    for (let c = 0; c < 3; c++) out[i * 3 + c] = Math.round(rgb[k][c] + (rgb[k + 1][c] - rgb[k][c]) * (at - k));
  }
  return out;
}

/** A grey mask picture in the chosen colours, as a data URL. */
export async function tintMask(png: string, name: MaskColour): Promise<string> {
  if (name === "grey") return imageUrl(png);
  const image = new Image();
  image.src = imageUrl(png);
  await image.decode();
  const canvas = document.createElement("canvas");
  canvas.width = image.width;
  canvas.height = image.height;
  const ctx = canvas.getContext("2d")!;
  ctx.drawImage(image, 0, 0);
  const pixels = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const map = gradient(MASK_COLOURS[name]);
  for (let i = 0; i < pixels.data.length; i += 4) {
    const v = pixels.data[i] * 3;
    pixels.data.set([map[v], map[v + 1], map[v + 2]], i);
  }
  ctx.putImageData(pixels, 0, 0);
  return canvas.toDataURL("image/png");
}

/** A height field's grey picture (16-bit PNGs show as 8-bit in the browser). */
export const heightPicture = (data: Result) => imageUrl(data.png);

// ---- display colours ------------------------------------------------------------------------------------------------
// Only for looking at a terrain that has no texture yet; the export keeps the core's own colours (`albedo`).

export interface Ramp {
  id: string;
  name: { en: string; pt: string };
  group: string;
  /** 256 colours, base64 */
  rgb: string;
}
export interface RampSet {
  credit: string;
  ramps: Ramp[];
}
export const rampBytes = (r: Ramp) => Uint8ClampedArray.from(atob(r.rgb), (c) => c.charCodeAt(0));
export const rampCss = (r: Ramp) => {
  const b = rampBytes(r);
  const stops = Array.from({ length: 12 }, (_, i) => Math.round((i * 255) / 11) * 3);
  return `linear-gradient(90deg,${stops.map((k) => `rgb(${b[k]},${b[k + 1]},${b[k + 2]})`).join(",")})`;
};

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (a: number, b: number, v: number) => {
  const t = clamp01((v - a) / (b - a));
  return t * t * (3 - 2 * t);
};

/** Slope (rise over run) and curvature (positive in hollows) of each cell, from the preview heights. */
function shape(data: Result, widthM: number) {
  const { side: n, heights } = coarser(reliefOfResult(data), 2049);
  const cell = spanMetres(data, widthM) / Math.max(1, n - 1);
  const slope = new Float32Array(n * n);
  const hollow = new Float32Array(n * n);
  const reach = Math.max(1, Math.round(n / 170));
  const at = (y: number, x: number) => heights[Math.max(0, Math.min(n - 1, y)) * n + Math.max(0, Math.min(n - 1, x))];
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const gx = (at(y, x + 1) - at(y, x - 1)) / (2 * cell);
      const gy = (at(y + 1, x) - at(y - 1, x)) / (2 * cell);
      const i = y * n + x;
      slope[i] = Math.hypot(gx, gy);
      hollow[i] = (at(y, x + reach) + at(y, x - reach) + at(y + reach, x) + at(y - reach, x) - 4 * at(y, x)) / (4 * reach * cell);
    }
  return { n, heights, slope, hollow };
}

function paint(n: number, colour: (i: number, out: [number, number, number]) => void): string {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = n;
  const ctx = canvas.getContext("2d")!;
  const image = ctx.createImageData(n, n);
  const c: [number, number, number] = [0, 0, 0];
  for (let i = 0; i < n * n; i++) {
    colour(i, c);
    image.data.set(c, i * 4);
    image.data[i * 4 + 3] = 255;
  }
  ctx.putImageData(image, 0, 0);
  return canvas.toDataURL("image/png");
}

/** Plain shaded relief, lit from the north-west: the backdrop of a mask or a painting. */
export function hillshade(data: Result, widthM: number): string {
  const { side: n, heights: p } = coarser(reliefOfResult(data), 1025);
  const cell = spanMetres(data, widthM) / Math.max(1, n - 1);
  // Flat land would be one grey: exaggerate until the typical slope reads.
  const lift = Math.min(12, Math.max(1, (0.22 * spanMetres(data, widthM)) / Math.max(1, data.max_m - data.min_m)));
  return paint(n, (i, c) => {
    const y = Math.floor(i / n);
    const x = i % n;
    const gx = ((p[y * n + Math.min(n - 1, x + 1)] - p[y * n + Math.max(0, x - 1)]) / (2 * cell)) * lift;
    const gy = ((p[Math.min(n - 1, y + 1) * n + x] - p[Math.max(0, y - 1) * n + x]) / (2 * cell)) * lift;
    const light = (0.5 * gx + 0.5 * gy + 0.71) / Math.sqrt(gx * gx + gy * gy + 1);
    c[0] = c[1] = c[2] = 28 + 205 * clamp01(light);
  });
}

/** A satellite ramp laid over the relief: height leads, hollows darken, ridges lighten, cliffs take the rock's tones. */
export function dress(data: Result, widthM: number, ground: Ramp, rock?: Ramp): string {
  const { n, heights, slope, hollow } = shape(data, widthM);
  const low = rampBytes(ground);
  const high = rock ? rampBytes(rock) : low;
  const range = Math.max(1e-6, data.max_m - data.min_m);
  return paint(n, (i, c) => {
    const h = (heights[i] - data.min_m) / range;
    const bend = Math.max(-1, Math.min(1, hollow[i] * 4));
    const steep = smooth(0.45, 1.05, slope[i]);
    const a = Math.round(255 * clamp01(0.12 + 0.72 * h - 0.3 * bend + 0.12 * slope[i])) * 3;
    const b = Math.round(255 * clamp01(0.42 + 0.3 * h - 0.38 * bend)) * 3;
    for (let k = 0; k < 3; k++) c[k] = low[a + k] + (high[b + k] - low[a + k]) * (rock ? steep : steep * 0.4);
  });
}
