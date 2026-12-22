// Selected, shown and final nodes (node --test runs TypeScript by type stripping; no build step).
import assert from "node:assert/strict";
import { test } from "node:test";
import { applyFocus, clampNode, follow, reliefOf, slice } from "../src/focus.ts";
import { append, removeNodes } from "../src/terrainGraph.ts";
import type { TerrainGraph } from "../src/items.ts";

const graph: TerrainGraph = {
  nodes: [
    { op: "mountain", amount: 38 },
    { op: "thermal", amount: 7, a: 0 },
    { op: "altitudeYL", amount: 45, a: 1 },
    { op: "surfaceYL", amount: 100, a: 1 },
  ],
  output: 3,
};

test("selecting a node keeps the final output", () => {
  const r = applyFocus(graph, { ...graph, output: 0 });
  assert.equal(r.selected, 0);
  assert.equal(r.graph.output, 3);
});

test("a height node added on the final output becomes final, any other addition does not", () => {
  const on = applyFocus(graph, append(graph, "terraces"));
  assert.deepEqual([on.graph.output, on.selected], [4, 4]);
  const mask = applyFocus(graph, append(graph, "slopeYL"));
  assert.deepEqual([mask.graph.output, mask.selected], [3, 4]);
  const branch = applyFocus(graph, append({ ...graph, output: 0 }, "terraces"));
  assert.deepEqual([branch.graph.output, branch.selected], [3, 4]);
});

test("a node inserted in a connection does not take the output", () => {
  const nodes = graph.nodes.map((n) => ({ ...n }));
  nodes[3].a = 4;
  const r = applyFocus(graph, { nodes: [...nodes, { op: "thermal", amount: 4, a: 1 }], output: 4 });
  assert.deepEqual([r.graph.output, r.selected], [3, 4]);
});

test("deleting nodes renumbers the final output, and picks the last node when it is gone", () => {
  const focus = { ...graph, output: 2 };
  assert.equal(applyFocus(graph, removeNodes(focus, [2]), { removed: [2] }).graph.output, 2);
  assert.equal(applyFocus(graph, removeNodes(focus, [3]), { removed: [3] }).graph.output, 2);
  assert.equal(follow(3, [0, 1]), 1);
  assert.equal(follow(1, [1]), null);
});

test("a template brings its own output", () => {
  assert.equal(applyFocus(graph, { nodes: graph.nodes.slice(0, 2), output: 1 }, { replace: true }).graph.output, 1);
  assert.equal(clampNode(9, graph), 3);
});

test("a slice holds only what the node depends on", () => {
  const s = slice(graph, 2);
  assert.deepEqual(s.nodes.map((n) => n.op), ["mountain", "thermal", "altitudeYL"]);
  assert.equal(s.output, 2);
  assert.equal(slice({ ...graph, nodes: [{ op: "noise", amount: 1 }, ...graph.nodes.map((n) => (n.a === undefined ? n : { ...n, a: n.a + 1 }))] }, 3).nodes[1].a, 0);
});

test("masks and colours are draped on the relief they read", () => {
  assert.equal(reliefOf(graph, 2), 1);
  assert.equal(reliefOf(graph, 0), 0);
  assert.equal(reliefOf({ ...graph, nodes: [...graph.nodes, { op: "maskPaint", amount: 5 }] }, 4), 3);
});
