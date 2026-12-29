// One evaluation per node and settings, shared by every view that shows it (generate_terrain). Results are kept for the
// last few nodes, so going back to a node is instant and two views of one node cost one request.
import { useEffect, useRef, useState } from "react";
import { feature } from "./api";
import { chain, slice } from "./focus";
import type { StringKey } from "./i18n";
import type { TerrainGraph, defaults } from "./items";
import type { City } from "./panels/CityOverlay";
import type { VectorSource } from "./vectorSources";

export interface NodeCost {
  node: number;
  op: StringKey;
  ms: number;
  resolution?: number;
  amount?: number;
  hit?: boolean;
}
export interface Report {
  nodes: number;
  edges: number;
  evaluated: number;
  elapsed_ms: number;
  retained_bytes: number;
  profile: NodeCost[];
}
/** What the map source seems to miss, measured against the land classes. */
export type MapGaps = { few_roads?: { road_km: number; built_km2: number }; few_trees?: { trees: number; forest_km2: number } };
export type LandMap = { credit: string; percent: Record<string, number>; classes: { id: number; name: string; namePt: string; color: string }[] };
export type Result = {
  /** picture of the land classes, one colour each */
  land?: string;
  world_range?: number;
  displacement?: { direction: [number, number]; shift: number[][] };
  report?: Report;
  kind?: "h" | "m" | "t";
  preview: number[][];
  /** a dense grid instead of the short list: 16-bit numbers from min_m to max_m, base64 */
  heights?: { side: number; data: string };
  png: string;
  albedo?: string;
  object_normal?: string;
  sky?: string;
  min_m: number;
  max_m: number;
  texture?: string;
  bundle?: string;
  city?: City;
  metadata?: {
    vectors_unavailable?: boolean;
    land?: LandMap;
    land_unavailable?: string;
    map_gaps?: MapGaps;
    bare_ground?: { lowered_max_m?: number; lowered_share?: number; unavailable?: string };
    width_m?: number;
    relief_check?: { differs: boolean; top_m: number; reference_top_m: number; slope_deg: number; reference_slope_deg: number };
    vector_failures?: { source: VectorSource }[];
    elevation_failures?: { source: string; error: string }[];
    imagery_failures?: { source: string; error: string }[];
    sources?: { vectors?: VectorSource; elevation?: string; imagery?: string };
    zoom: number;
    pixel_origin: number[];
    width: number;
    height: number;
    credits: string[];
    requested_bbox_4326?: number[];
  };
  vectors?: unknown;
};

export interface Request {
  graph: TerrainGraph;
  node: number;
  settings: typeof defaults;
  samples: number;
  /** ground width in metres for full lighting, or undefined for none */
  shading?: number;
  /** ground width in metres: slopes and stones depend on it */
  ground: number;
}

/** The views compute what they can show; an export computes the whole size. */
export const screenSize = (size: number, samples: number) => Math.min(size, Math.max(2049, samples));

const KEEP = 8;
/** `order` is the node list when it was computed: the report names nodes by their number then. */
const done = new Map<string, { result: Promise<Result>; order: number[] }>();

/** Positions and names do not change the terrain. */
const plain = (g: TerrainGraph) => ({ ...g, nodes: g.nodes.map(({ x: _x, y: _y, label: _l, group: _g, ...n }) => n) });
const keyOf = (r: Request) => JSON.stringify([slice(plain(r.graph), r.node), { ...r.settings, size: screenSize(r.settings.size, r.samples) }, r.samples, r.shading, r.ground]);

function run(r: Request, key: string): Promise<Result> {
  const known = done.get(key);
  if (known) {
    done.delete(key);
    done.set(key, known); // most recent last
    return known.result;
  }
  const { seed, relief, roughness, erosion } = r.settings;
  const size = screenSize(r.settings.size, r.samples);
  const made = feature<Result>("generate_terrain", {
    seed, size, relief, roughness, erosion,
    samples: r.samples,
    shading_width: r.shading,
    ground: r.ground,
    graph: { ...plain(r.graph), output: r.node },
  });
  done.set(key, { result: made, order: chain(r.graph, r.node) });
  made.catch(() => done.delete(key));
  while (done.size > KEEP) done.delete(done.keys().next().value!);
  return made;
}

export interface Evaluation {
  data?: Result;
  error: string;
  pending: boolean;
}

/** The result for a node; while a big grid is computed, a 257 px draft shows first. `null` = nothing to evaluate. */
export function useEvaluation(request: Request | null, onReport?: (report: Report) => void): Evaluation {
  const [state, setState] = useState<Evaluation>({ error: "", pending: true });
  const latest = useRef(request);
  latest.current = request;
  const report = useRef(onReport);
  report.current = onReport;
  const key = request ? keyOf(request) : "";
  useEffect(() => {
    const r = latest.current;
    if (!r) return setState({ error: "", pending: false });
    let active = true;
    const finish = (data: Result) => {
      if (!active) return;
      setState({ data, error: "", pending: false });
      if (!data.report) return;
      const then = done.get(key)?.order;
      const now = chain(r.graph, r.node);
      report.current?.({ ...data.report, profile: data.report.profile.map((c) => ({ ...c, node: now[then?.indexOf(c.node) ?? -1] ?? c.node })) });
    };
    const fail = (e: Error) => active && setState({ error: e.message, pending: false });
    if (done.has(key)) {
      run(r, key).then(finish, fail);
      return () => {
        active = false;
      };
    }
    setState((s) => ({ ...s, error: "", pending: true }));
    const timer = window.setTimeout(async () => {
      try {
        if (r.settings.size > 513) {
          const draft = { ...r, settings: { ...r.settings, size: 257 }, samples: 129 };
          const quick = await run(draft, keyOf(draft));
          if (!active) return;
          setState({ data: quick, error: "", pending: true });
        }
        finish(await run(r, key));
      } catch (e) {
        fail(e as Error);
      }
    }, 180);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [key]);
  return state;
}
