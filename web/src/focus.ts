// Three roles a node can have, kept apart: selected (Properties shows it, clicking picks it), shown (a view follows the
// selection unless it is pinned) and final (graph.output: what Export writes). Panels edit a "focus graph", whose
// `output` is the selected node; `applyFocus` turns their edit back into the document. Pure, tested in focus.test.ts.
import { catalog, type defaults, type TerrainGraph } from "./items.ts";
import { keys } from "./terrainGraph.ts";

/** How a panel changed the graph, when the node list alone does not tell. */
export interface GraphEdit {
  /** a whole new graph (template, real area): its own output becomes final */
  replace?: boolean;
  /** height, seed and roughness the new graph was made for */
  terrain?: Partial<typeof defaults>;
  /** indices deleted from the previous list */
  removed?: number[];
}
export type ChangeGraph = (graph: TerrainGraph, how?: GraphEdit) => void;

export const clampNode = (i: number, graph: TerrainGraph) => (i >= 0 && i < graph.nodes.length ? i : graph.output);

/** Where the node `i` is after deleting `removed`, or null when it was one of them. */
export function follow(i: number, removed: number[]): number | null {
  return removed.includes(i) ? null : i - removed.filter((r) => r < i).length;
}

export function applyFocus(doc: TerrainGraph, next: TerrainGraph, how: GraphEdit = {}): { graph: TerrainGraph; selected: number } {
  const selected = next.output;
  if (how.replace) return { graph: next, selected };
  const last = next.nodes.length - 1;
  let final = doc.output;
  if (how.removed) final = follow(final, how.removed) ?? last;
  else if (next.nodes.length === doc.nodes.length + 1) {
    const added = next.nodes[last];
    const inserted = next.nodes.some((n, i) => i !== last && keys.some((k) => n[k] === last));
    // A height node added on top of the final one continues the chain, so it becomes the final output.
    if (!inserted && catalog[added.op].out === "h" && keys.some((k) => added[k] === doc.output)) final = last;
  }
  return { graph: { ...next, output: clampNode(final, { ...next, output: last }) }, selected };
}

/** The nodes `i` depends on, in evaluation order, itself last. */
export function chain(graph: TerrainGraph, i: number): number[] {
  const order: number[] = [];
  const visit = (j: number) => {
    if (order.includes(j)) return;
    for (const k of keys) if (graph.nodes[j][k] !== undefined) visit(graph.nodes[j][k]!);
    order.push(j);
  };
  visit(i);
  return order;
}

/** `chain` as a graph of its own, renumbered: two graphs with the same slice give the same result. */
export function slice(graph: TerrainGraph, i: number): TerrainGraph {
  const order = chain(graph, i);
  return {
    ...graph,
    output: order.length - 1,
    nodes: order.map((j) => {
      const n = { ...graph.nodes[j] };
      for (const k of keys) if (n[k] !== undefined) n[k] = order.indexOf(n[k]!);
      return n;
    }),
  };
}

/** The relief a mask or colour is draped on: its nearest height ancestor, else the final output when that is a height. */
export function reliefOf(graph: TerrainGraph, i: number): number | null {
  if (catalog[graph.nodes[i].op].out === "h") return i;
  const queue = [i];
  const seen = new Set(queue);
  while (queue.length) {
    const j = queue.shift()!;
    if (catalog[graph.nodes[j].op].out === "h") return j;
    for (const k of keys) {
      const from = graph.nodes[j][k];
      if (from !== undefined && !seen.has(from)) {
        seen.add(from);
        queue.push(from);
      }
    }
  }
  return catalog[graph.nodes[graph.output].op].out === "h" ? graph.output : null;
}
