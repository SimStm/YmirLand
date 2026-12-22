import assert from "node:assert/strict";
import { test } from "node:test";
import { STRINGS } from "../src/i18n.ts";
import { catalog, nodeSettings, taps, type TerrainGraph } from "../src/items.ts";
import { accepts, append, connectMissing, missing, search } from "../src/terrainGraph.ts";

test("every named setting and choice has a text in both languages", () => {
  for (const [op, rules] of Object.entries(nodeSettings)) {
    assert.ok(op in catalog, op);
    for (const [name, rule] of Object.entries(rules!)) {
      assert.ok(`set_${name}` in STRINGS, `set_${name}`);
      if (name !== "ramp") for (const c of rule.choices ?? []) assert.ok(`pick_${c}` in STRINGS, `pick_${c}`);
    }
  }
});

test("a map node reads only a simulation that leaves maps", () => {
  const g: TerrainGraph = { nodes: [{ op: "mountain", amount: 40 }, { op: "erodeYL", amount: 50, a: 0 }], output: 0 };
  const more = append(g, "tapYL");
  assert.equal(more.nodes[2].a, 1); // the erosion, though the mountain was selected
  assert.equal(accepts(more.nodes, 0, 2, "a"), false);
  assert.equal(accepts(more.nodes, 1, 2, "a"), true);
  for (const op of Object.keys(taps)) assert.ok(op in catalog);
  const layer = append(append(append(g, "rampYL"), "rampYL"), "layerYL");
  assert.equal(layer.nodes.at(-1)!.c, undefined); // an optional port waits for the person
});

test("connectMissing links the nearest node of the right kind and leaves what has no candidate", () => {
  const g: TerrainGraph = { nodes: [{ op: "mountain", amount: 40 }, { op: "erodeYL", amount: 50 }, { op: "rampYL", amount: 40 }, { op: "surfaceYL", amount: 100 }], output: 3 };
  assert.deepEqual(missing(g.nodes, 3), ["a", "b"]);
  const done = connectMissing(g, 3);
  assert.equal(done.nodes[3].b, 2);
  for (const i of [1, 2, 3]) assert.deepEqual(missing(done.nodes, i), []);
  const alone: TerrainGraph = { nodes: [{ op: "erodeYL", amount: 50 }], output: 0 };
  assert.deepEqual(missing(connectMissing(alone, 0).nodes, 0), ["a"]);
});

test("quick insert finds by initials, by start of the name and reads the amount", () => {
  const name = (op: keyof typeof catalog) => STRINGS[op].en;
  assert.deepEqual([search("river er 70", name).ops[0], search("river er 70", name).amount], ["erodeYL", 70]);
  assert.equal(search("er", (op) => STRINGS[op].pt).ops[0], "erodeYL"); // "Erosão por rios"
  assert.equal(search("satel", name).ops[0], "rampYL");
  assert.equal(search("zzz", name).ops.length, 0);
  assert.equal(search("vulcao", (op) => STRINGS[op].pt).ops[0], "volcano");
});
