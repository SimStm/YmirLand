// The preview heights as one typed grid, whatever way the core sent them: a short list, or 16-bit numbers when dense.
import type { Result } from "./evaluate";

export interface Relief {
  side: number;
  /** metres, rows from north to south */
  heights: Float32Array;
}

const kept = new WeakMap<object, Relief>();

export function reliefOfResult(data: Pick<Result, "preview" | "heights" | "min_m" | "max_m">): Relief {
  const known = kept.get(data);
  if (known) return known;
  let made: Relief;
  if (data.heights) {
    const text = atob(data.heights.data);
    const bytes = new Uint8Array(text.length);
    for (let i = 0; i < text.length; i++) bytes[i] = text.charCodeAt(i);
    const levels = new DataView(bytes.buffer);
    const side = data.heights.side;
    const heights = new Float32Array(side * side);
    const step = (data.max_m - data.min_m) / 65535;
    for (let i = 0; i < heights.length; i++) heights[i] = data.min_m + levels.getUint16(i * 2, true) * step;
    made = { side, heights };
  } else {
    const side = data.preview.length;
    const heights = new Float32Array(side * side);
    data.preview.forEach((row, y) => heights.set(row, y * side));
    made = { side, heights };
  }
  kept.set(data, made);
  return made;
}

/** Height between samples; u goes east and v south, both from 0 to 1. */
export function heightAt({ side, heights }: Relief, u: number, v: number): number {
  const x = Math.max(0, Math.min(1, u)) * (side - 1);
  const y = Math.max(0, Math.min(1, v)) * (side - 1);
  const i = Math.min(side - 2, Math.floor(x));
  const j = Math.min(side - 2, Math.floor(y));
  const a = x - i;
  const b = y - j;
  const k = j * side + i;
  return (heights[k] * (1 - a) + heights[k + 1] * a) * (1 - b) + (heights[k + side] * (1 - a) + heights[k + side + 1] * a) * b;
}

/** A smaller grid that keeps every n-th sample, up to `limit` on a side. */
export function coarser(r: Relief, limit: number): Relief {
  const step = Math.ceil((r.side - 1) / (limit - 1));
  if (step <= 1) return r;
  const side = Math.floor((r.side - 1) / step) + 1;
  const heights = new Float32Array(side * side);
  for (let y = 0; y < side; y++) for (let x = 0; x < side; x++) heights[y * side + x] = r.heights[y * step * r.side + x * step];
  return { side, heights };
}
