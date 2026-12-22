// App preferences, kept in localStorage and validated with Zod on load (a broken or old value falls back to defaults,
// key by key, never crashes). Add the app's own preferences as new keys with defaults.
import { useSyncExternalStore } from "react";
import { z } from "zod";
import { APP } from "./brand";
import { VECTOR_IDS } from "./vectorSources";

/** Settings of one view, "editor:<n>" (each instance has its own). */
export const EditorCfg = z.object({
  /** 3D relief or flat 2D picture */
  mode: z.enum(["3d", "2d"]).default("3d"),
  /** the ground grid in 3D, a ten-part grid in 2D */
  grid: z.boolean().default(true),
  /** 50..800 % */
  zoom: z.number().min(50).max(800).default(100),
  /** show the item's details card */
  details: z.boolean().default(true),
});
export type EditorCfg = z.infer<typeof EditorCfg>;
export const defaultEditor = (patch: Partial<EditorCfg> = {}): EditorCfg => EditorCfg.parse(patch);
/** The second view starts flat, so the default layout shows 3D and 2D side by side. */
export const editorDefaults = (id: string) => defaultEditor({ mode: id === "editor:2" ? "2d" : "3d" });

const Triple = z.tuple([z.number(), z.number(), z.number()]);
export const SavedCamera = z.object({ name: z.string().min(1).max(40), offset: Triple, pan: Triple });
export type SavedCamera = z.infer<typeof SavedCamera>;

const Prefs = z.object({
  lang: z.enum(["pt", "en"]).default("pt"),
  theme: z.enum(["dark", "light", "system"]).default("dark"),
  accent: z.enum(["green", "blue", "amber", "violet"]).default(APP.accent),
  density: z.enum(["comfortable", "compact"]).default("comfortable"),
  /** the dock layout tree; checked by layout.ts */
  layout: z.unknown().optional(),
  /** the arrangement `layout` was saved for (layout.ts LAYOUT_REV) */
  layoutRev: z.number().int().default(1),
  editors: z.record(z.string(), EditorCfg).default({}),
  explorer: z
    .object({
      sort: z.enum(["manual", "name", "kind"]).default("manual"),
      showDisabled: z.boolean().default(true),
    })
    .prefault({}),
  inspector: z
    .object({
      closed: z.record(z.string(), z.boolean()).default({}),
      inlineHelp: z.boolean().default(false),
    })
    .prefault({}),
  /** roads and buildings of the real map: the main source, then its fallbacks in order */
  vectorSources: z.array(z.enum(VECTOR_IDS)).min(1).default(["osm", "overture"]),
  /** relief and image of the real map: what to ask when the main source fails, in order (built-in ids or custom:<id>) */
  elevationFallbacks: z.array(z.string().max(80)).max(8).default(["terrarium", "copernicus"]),
  imageryFallbacks: z.array(z.string().max(80)).max(8).default(["eox", "sentinel2"]),
  confirmDelete: z.boolean().default(true),
  /** the welcome window at start */
  welcome: z.boolean().default(true),
  /** time of each node on its card */
  nodeTimes: z.boolean().default(true),
  /** the 3D view floating over the graph when no view panel is open */
  floatView: z.boolean().default(true),
  /** tab of the Properties panel */
  propsTab: z.enum(["node", "terrain", "output"]).default("node"),
  /** saved cameras of the 3D view, relative to the terrain's size */
  cameras: z.array(SavedCamera).max(24).default([]),
  /** the project file opened last (reopened at start) */
  lastProject: z.string().nullable().default(null),
});
export type Prefs = z.infer<typeof Prefs>;

const KEY = `${APP.slug}.prefs`;

function read(): Prefs {
  let raw: unknown = {};
  try {
    raw = JSON.parse(localStorage.getItem(KEY) ?? "{}");
  } catch {
    raw = {};
  }
  const parsed = Prefs.safeParse(raw);
  if (parsed.success) return parsed.data;
  // keep what is valid, key by key, instead of dropping everything for one bad value
  const out: Record<string, unknown> = {};
  if (raw && typeof raw === "object") {
    for (const [k, v] of Object.entries(raw as object)) {
      if (Prefs.safeParse({ [k]: v }).success) out[k] = v;
    }
  }
  const again = Prefs.safeParse(out);
  return again.success ? again.data : Prefs.parse({});
}

let current: Prefs = read();
const listeners = new Set<() => void>();

export function getPrefs(): Prefs {
  return current;
}

export function setPrefs(patch: Partial<Prefs> | ((p: Prefs) => Partial<Prefs>)): void {
  const delta = typeof patch === "function" ? patch(current) : patch;
  current = { ...current, ...delta };
  try {
    localStorage.setItem(KEY, JSON.stringify(current));
  } catch {
    /* storage full or blocked: the session still works */
  }
  listeners.forEach((l) => l());
}

export function resetPrefs(): void {
  current = Prefs.parse({});
  localStorage.removeItem(KEY);
  listeners.forEach((l) => l());
}

export function usePrefs(): Prefs {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    () => current,
  );
}

