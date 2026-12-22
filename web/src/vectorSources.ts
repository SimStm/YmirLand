/** Sources of roads and buildings, by the ids of `extract_area` `vector_sources` (ymirland/vector_sources.py). */
export const VECTOR_SOURCES = { osm: "OpenStreetMap · Overpass", overture: "Overture Maps" } as const;
export type VectorSource = keyof typeof VECTOR_SOURCES;
export const VECTOR_IDS = Object.keys(VECTOR_SOURCES) as VectorSource[];

/** Sources offered at `slot` (0 is the main one, the rest are fallbacks): all but the ones chosen before it. */
export const choicesAt = <T extends string>(order: T[], slot: number, all: T[]) => all.filter((id) => !order.slice(0, slot).includes(id));
export const vectorChoices = (order: VectorSource[], slot: number, all = VECTOR_IDS) => choicesAt(order, slot, all);

/** `order` with `id` at `slot`; an id already in the list trades places. "" ends the list there (no more fallbacks). */
export function chooseVector<T extends string>(order: T[], slot: number, id: T | ""): T[] {
  if (!id) return order.slice(0, Math.max(1, slot));
  const next = [...order];
  const from = next.indexOf(id);
  if (from >= 0 && slot < next.length) next[from] = next[slot];
  next[slot] = id;
  return next;
}

/** Elevation and imagery: the saved fallbacks as used with `main`, without it and without the ones that cannot answer. */
export const fallbacksFor = (main: string, saved: string[], usable: (id: string) => boolean) => [...new Set(saved)].filter((id) => id !== main && usable(id));

/** The saved fallbacks after the main source changes: a fallback that becomes the main one leaves its place to the old. */
export const afterMain = (saved: string[], was: string, id: string) => (saved.includes(id) && !saved.includes(was) ? saved.map((s) => (s === id ? was : s)) : saved);
