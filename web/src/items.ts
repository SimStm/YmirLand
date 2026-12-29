// The demo document: a list of items the shell panels edit (explorer, editor, inspector). Pure functions only, so
// undo / redo is a stack of documents and the rules are unit-tested (web/tests/items.test.ts). A real app replaces this
// file with its own document model and keeps the same shape: pure edits in, a new document out. The same rules are
// checked by the server before a project is written (ymirland/project.py): keep both in step.
import { z } from "zod";
import settingsFile from "../../ymirland/node_settings.json" with { type: "json" };

export const KINDS = ["note", "task", "asset"] as const;
export const COLORS = ["slate", "green", "blue", "amber", "violet", "red"] as const;

export const ItemSchema = z.object({
  id: z.string().min(1),
  name: z.string().trim().min(1).max(80),
  kind: z.enum(KINDS),
  color: z.enum(COLORS),
  /** 0..100 */
  size: z.number().min(0).max(100),
  enabled: z.boolean(),
  notes: z.string().max(2000),
  /** an asset's file, relative to the project folder (assets/...) */
  file: z.string().optional(),
});
export type Item = z.infer<typeof ItemSchema>;

export const defaults = { seed: 42, size: 513, relief: 600, roughness: 60, erosion: 4 };
export const stackFilters=["thermal","terraces","smoothYL","warpYL","scaleYL","rotateYL","invert","mirrorYL"] as const;
export const catalog = {
  transferYL: {out:"h",ports:"hhm",amount:100},
  swatchYL: {out:"t",ports:"h",amount:50},
  stackYL: {out:"h",ports:"h-m",amount:100},
  receiveYL: {out:"h",ports:"h",amount:0},
  modelYL: {out:"h",ports:"",amount:0},
  hydroYL: {out:"h",ports:"h-m",amount:55},
  floodYL: {out:"h",ports:"h-m",amount:40},
  depthYL: {out:"m",ports:"h-m",amount:40},
  sedimentYL: {out:"m",ports:"h-m",amount:55},
  pigmentYL: {out:"t",ports:"htm",amount:65},
  talusYL: {out:"h",ports:"h-m",amount:50},
  glacierYL: {out:"h",ports:"h-m",amount:65},
  floesYL: {out:"m",ports:"h-m",amount:65},
  polarYL: {out:"t",ports:"h-m",amount:65},
  iceYL: {out:"h",ports:"h-m",amount:65},
  snowDepthYL: {out:"m",ports:"h-m",amount:55},
  forestYL: {out:"m",ports:"h-m",amount:60},
  ecologyYL: {out:"t",ports:"h-m",amount:60},
  runoffYL: {out:"m",ports:"h-m",amount:55},
  streamYL: {out:"h",ports:"h-m",amount:70},
  pathYL: {out:"m",ports:"",amount:20},
  roadYL: {out:"h",ports:"h-m",amount:50},
  brushYL: {out:"h",ports:"h-m",amount:40},
  rocksYL: {out:"h",ports:"h-m",amount:45},
  moveYL: {out:"h",ports:"h-m",amount:55},
  strataYL: {out:"m",ports:"h",amount:40},
  contourYL: {out:"t",ports:"h",amount:36},
  wetYL: {out:"t",ports:"h",amount:42},
  wearYL: {out:"t",ports:"h",amount:42},
  paletteYL: {out:"t",ports:"ht",amount:50},
  gradeYL: {out:"t",ports:"t",amount:50},
  aoYL: {out:"m",ports:"h",amount:40},
  biomeYL: {out:"m",ports:"h",amount:50},
  riverYL: {out:"h",ports:"h-m",amount:25},
  debrisYL: {out:"m",ports:"h",amount:35},
  sandYL: {out:"h",ports:"h-m",amount:25},
  portalYL: {out:"h",ports:"h",amount:0},
  repeatYL: {out:"h",ports:"h-m",amount:3},
  switchYL: {out:"h",ports:"hh",amount:0},
  logicYL: {out:"m",ports:"mm",amount:0},
  combineYL: {out:"h",ports:"hh-h",amount:45},
  cacheYL: {out:"h",ports:"h",amount:0},
  slopeRock: {out:"t",ports:"h",amount:30},
  lutYL: {out:"t",ports:"h",amount:45},
  maskPaint: {out:"m",ports:"",amount:25},

  "ridges": {
    "out": "h",
    "ports": "",
    "amount": 0
  },
  "mountain": {
    "out": "h",
    "ports": "",
    "amount": 52
  },
  "crater": {
    "out": "h",
    "ports": "",
    "amount": 48
  },
  "mesa": {
    "out": "h",
    "ports": "",
    "amount": 52
  },
  "dunes": {
    "out": "h",
    "ports": "",
    "amount": 48
  },
  "canyon": {
    "out": "h",
    "ports": "",
    "amount": 35
  },
  "volcano": {
    "out": "h",
    "ports": "",
    "amount": 34
  },
  "islands": {
    "out": "h",
    "ports": "",
    "amount": 35
  },
  "noise": {
    "out": "h",
    "ports": "",
    "amount": 40
  },
  "heightfile": {
    "out": "h",
    "ports": "",
    "amount": 100
  },
  "thermal": {
    "out": "h",
    "ports": "h-m",
    "amount": 4
  },
  "terraces": {
    "out": "h",
    "ports": "h-m",
    "amount": 8
  },
  "invert": {
    "out": "h",
    "ports": "h-m",
    "amount": 0
  },
  "mix": {
    "out": "h",
    "ports": "hhm",
    "amount": 50
  },
  "addHeight": {
    "out": "h",
    "ports": "hhm",
    "amount": 50
  },
  "maximum": {
    "out": "h",
    "ports": "hhm",
    "amount": 100
  },
  "subtract": {
    "out": "h",
    "ports": "hhm",
    "amount": 50
  },
  "smoothYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 30
  },
  "warpYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 25
  },
  "rotateYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 25
  },
  "mirrorYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 0
  },
  "scaleYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 65
  },
  "snowYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 55
  },
  "waterYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 30
  },
  "rainYL": {
    "out": "h",
    "ports": "h-m",
    "amount": 35
  },
  "altitudeYL": {
    "out": "m",
    "ports": "h",
    "amount": 48
  },
  "slopeYL": {
    "out": "m",
    "ports": "h",
    "amount": 35
  },
  "curvatureYL": {
    "out": "m",
    "ports": "h",
    "amount": 50
  },
  "flowYL": {
    "out": "m",
    "ports": "h",
    "amount": 40
  },
  "shoreYL": {
    "out": "m",
    "ports": "h",
    "amount": 30
  },
  "maskFile": {
    "out": "m",
    "ports": "",
    "amount": 100
  },
  "reverseYL": {
    "out": "m",
    "ports": "m",
    "amount": 0
  },
  "maskMix": {
    "out": "m",
    "ports": "mm",
    "amount": 100
  },
  "textureFile": {
    "out": "t",
    "ports": "",
    "amount": 100
  },
  mineralYL: {out:"t",ports:"hmm",amount:85},
  "colorYL": {
    "out": "t",
    "ports": "h",
    "amount": 50
  },
  "normalYL": {
    "out": "t",
    "ports": "h",
    "amount": 50
  },
  "blendYL": {
    "out": "t",
    "ports": "ttm",
    "amount": 100
  },
  "surfaceYL": {
    "out": "h",
    "ports": "htm",
    "amount": 100
  },
  rampYL: {out:"t",ports:"h-m",amount:45},
  layerYL: {out:"t",ports:"ttmh",amount:100},
  weatherYL: {out:"t",ports:"thm",amount:60},
  carryYL: {out:"t",ports:"thm",amount:60},
  rangeYL: {out:"m",ports:"h-m",amount:35},
  landYL: {out:"t",ports:"t-m",amount:0},
  landMaskYL: {out:"m",ports:"t",amount:0},
  erodeYL: {out:"h",ports:"h-m",amount:55},
  snowfieldYL: {out:"h",ports:"h-m",amount:50},
  tapYL: {out:"m",ports:"h",amount:50},
  levelsYL: {out:"h",ports:"h-m",amount:100},
  mergeYL: {out:"h",ports:"hhm",amount:100},
  cellsYL: {out:"h",ports:"",amount:60},
  gradientYL: {out:"h",ports:"",amount:60},
  bedsYL: {out:"h",ports:"h-m",amount:60},
  slabsYL: {out:"h",ports:"h-m",amount:60},
  jointsYL: {out:"h",ports:"h-m",amount:45},
  iceCutYL: {out:"h",ports:"h-m",amount:60},
  rockfallYL: {out:"h",ports:"h-m",amount:60},
  windSandYL: {out:"h",ports:"h-m",amount:45},
  meanderYL: {out:"h",ports:"h-m",amount:50},
  plantsYL: {out:"h",ports:"h-m",amount:65}
} as const;
export type Op = keyof typeof catalog;
/** Settings a node starts with when it is added; projects already saved keep what they had. */
export const starting:Partial<Record<Op,Record<string,number|string>>> = {erodeYL:{style:"valleys"},snowfieldYL:{bury:50},talusYL:{style:"repose"},iceCutYL:{style:"sheet"},bedsYL:{style:"sheets",dip:20},jointsYL:{shift:35},
  ridges:{style:"natural"},mountain:{style:"natural"},volcano:{style:"natural"},canyon:{style:"natural"},islands:{style:"natural"}};
/** The named settings of the newer nodes and the maps their simulations leave: the list the core checks. */
export interface SettingRule { default:number|string; min?:number; max?:number; choices?:string[] }
export const nodeSettings = settingsFile.settings as Partial<Record<Op,Record<string,SettingRule>>>;
export const taps = settingsFile.taps as Partial<Record<Op,string[]>>;
/** Ports that may stay empty, besides every mask. */
export const optionalPorts:Partial<Record<Op,string[]>> = {layerYL:["c"]};
const GraphSchema = z.object({
  world:z.object({x:z.number().int().min(-1000000).max(1000000),z:z.number().int().min(-1000000).max(1000000),
    width:z.number().int().min(1).max(1000000)}).optional(),
  variables:z.string().max(2048).optional(),
  nodes: z.array(z.object({ op: z.enum(Object.keys(catalog) as [Op,...Op[]]),
    sourceX:z.number().optional(),sourceY:z.number().optional(),destX:z.number().optional(),destY:z.number().optional(),
    radius:z.number().optional(),feather:z.number().optional(),colors:z.array(z.string()).min(2).max(12).optional(),
    set:z.record(z.string(),z.union([z.number().int(),z.string()])).optional(),
    /** also written to layers/ in the package */
    export:z.boolean().optional(),
    group:z.string().max(120).optional(), loops:z.number().int().min(0).max(12).optional(),
    layers:z.array(z.object({op:z.enum(stackFilters),amount:z.number().int(),disabled:z.boolean().optional()}).passthrough()).max(12).optional(),
    model:z.string().max(6000000).optional(), up:z.enum(["Y","Z"]).optional(), metres:z.number().optional(),
    expression:z.string().max(160).optional(), resolution:z.number().int().optional(),
    phases:z.array(z.object({amount:z.number().int().min(0).max(100),iterations:z.number().int().min(1).max(48),
      rain:z.number().int().min(0).max(100),evaporation:z.number().int().min(0).max(100)})).max(12).optional(),
    hold:z.boolean().optional(),
    iterations:z.number().int().min(1).max(48).optional(),
    broad:z.number().int().min(0).max(100).optional(),
    channel:z.enum(["suspended","flow","wear","deposits"]).optional(),
    rain:z.number().int().min(0).max(100).optional(), evaporation:z.number().int().min(0).max(100).optional(),
    sea:z.number().int().min(0).max(100).optional(), snowline:z.number().int().min(0).max(100).optional(),
    overhang:z.number().int().min(0).max(25).optional(),
    ledge:z.number().int().min(0).max(100).optional(),
    transition:z.number().int().min(1).max(100).optional(),
    bearing:z.number().int().min(0).max(360).optional(),
    drift:z.number().int().min(0).max(100).optional(),
    fragment:z.number().int().min(0).max(100).optional(),
    freeze:z.number().int().min(0).max(100).optional(),
    threshold:z.number().int().min(0).max(100).optional(),
    amount:z.number().int(), a:z.number().int().optional(), b:z.number().int().optional(),
    mask:z.number().int().optional(), c:z.number().int().optional(), brushWidth:z.number().int().min(1).max(100).optional(), points:z.array(z.tuple([z.number(),z.number()])).optional(), x:z.number().optional(), y:z.number().optional(),
    label:z.string().optional(), bypass:z.boolean().optional(), image:z.string().optional(), credits:z.string().optional(), width_m:z.number().min(1).max(1000000).optional(), low:z.number().optional(), high:z.number().optional(),
  }).passthrough()).min(1).max(64), output:z.number().int(),
}).passthrough();
export type TerrainGraph = z.infer<typeof GraphSchema>;
/** Horizontal size in metres used by the preview and every export: world cell, real area, or the chosen width. */
export function groundWidth(graph:TerrainGraph,fallback:number){
  return graph.world?.width??graph.nodes.find(n=>n.op==="heightfile"&&n.width_m)?.width_m??fallback;
}
export const DocSchema = z.object({ graph: GraphSchema.optional(), terrain: z.object({
  seed: z.number().int().min(0).max(999999), size: z.number().refine(v => [257,513,1025,2049,4097,8193].includes(v)),
  relief: z.number().int().min(1).max(9000), roughness: z.number().int().min(0).max(100),
  erosion: z.number().int().min(0).max(30),
}).passthrough().optional(), name: z.string(), items: z.array(ItemSchema) }).passthrough();
export type Doc = z.infer<typeof DocSchema>;

export const sampleDoc = (): Doc => ({
  name: "Untitled",
  items: [
    { id: "a", name: "Welcome", kind: "note", color: "blue", size: 60, enabled: true, notes: "" },
    { id: "b", name: "Check ridge profiles", kind: "task", color: "amber", size: 40, enabled: true, notes: "" },
    { id: "c", name: "Export height field", kind: "task", color: "green", size: 30, enabled: false, notes: "" },
    { id: "d", name: "Logo", kind: "asset", color: "violet", size: 80, enabled: true, notes: "" },
  ],
});

/** A fresh id not used in `doc`. */
export function newId(doc: Doc): string {
  const used = new Set(doc.items.map((i) => i.id));
  for (let n = doc.items.length + 1; ; n++) {
    const id = `i${n.toString(36)}`;
    if (!used.has(id)) return id;
  }
}

/** A name not used in `doc`: "Name", "Name 2", "Name 3"… */
export function uniqueName(doc: Doc, base: string): string {
  const names = new Set(doc.items.map((i) => i.name.toLowerCase()));
  if (!names.has(base.toLowerCase())) return base;
  const stem = base.replace(/ \d+$/, "");
  for (let n = 2; ; n++) if (!names.has(`${stem} ${n}`.toLowerCase())) return `${stem} ${n}`;
}

export function addItem(doc: Doc, base = "New item", at = doc.items.length): { doc: Doc; id: string } {
  const id = newId(doc);
  const item: Item = { id, name: uniqueName(doc, base), kind: "note", color: "slate", size: 50, enabled: true, notes: "" };
  const items = [...doc.items];
  items.splice(Math.max(0, Math.min(at, items.length)), 0, item);
  return { doc: { ...doc, items }, id };
}

/** Change fields of one item; an invalid result (empty name, size out of range) leaves the document unchanged. */
export function updateItem(doc: Doc, id: string, patch: Partial<Omit<Item, "id">>): Doc {
  const items = doc.items.map((i) => {
    if (i.id !== id) return i;
    const next = ItemSchema.safeParse({ ...i, ...patch });
    return next.success ? next.data : i;
  });
  return items.some((x, k) => x !== doc.items[k]) ? { ...doc, items } : doc;
}

export function duplicateItems(doc: Doc, ids: string[]): { doc: Doc; ids: string[] } {
  let d = doc;
  const made: string[] = [];
  for (const id of ids) {
    const at = d.items.findIndex((i) => i.id === id);
    if (at < 0) continue;
    const src = d.items[at];
    const copy: Item = { ...src, id: newId(d), name: uniqueName(d, src.name) };
    const items = [...d.items];
    items.splice(at + 1, 0, copy);
    d = { ...d, items };
    made.push(copy.id);
  }
  return { doc: d, ids: made };
}

export function removeItems(doc: Doc, ids: string[]): Doc {
  const gone = new Set(ids);
  return { ...doc, items: doc.items.filter((i) => !gone.has(i.id)) };
}

/** Move the item `id` to the index `to` (clamped). */
export function moveItem(doc: Doc, id: string, to: number): Doc {
  const from = doc.items.findIndex((i) => i.id === id);
  if (from < 0) return doc;
  const items = [...doc.items];
  const [it] = items.splice(from, 1);
  items.splice(Math.max(0, Math.min(to, items.length)), 0, it);
  return { ...doc, items };
}
