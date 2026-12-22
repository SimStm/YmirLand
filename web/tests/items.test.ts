// Demo document rules (node --test runs TypeScript by type stripping; no build step).
import assert from "node:assert/strict";
import { test } from "node:test";
import { DocSchema, defaults, addItem, duplicateItems, moveItem, removeItems, sampleDoc, uniqueName, updateItem } from "../src/items.ts";

test("new items get unique ids and names and land where asked", () => {
  const d0 = sampleDoc();
  const a = addItem(d0, "Welcome", 1);
  assert.equal(a.doc.items[1].id, a.id);
  assert.equal(a.doc.items[1].name, "Welcome 2");
  assert.equal(new Set(a.doc.items.map((i) => i.id)).size, a.doc.items.length);
  assert.equal(d0.items.length, 4, "the original document is not changed");
});

test("uniqueName counts up from an existing number", () => {
  const d = addItem(addItem(sampleDoc(), "Logo").doc, "Logo").doc;
  assert.equal(uniqueName(d, "Logo 2"), "Logo 4");
});

test("an invalid edit leaves the document as it was", () => {
  const d = sampleDoc();
  assert.equal(updateItem(d, "a", { name: "   " }), d);
  assert.equal(updateItem(d, "a", { size: 500 }), d);
  const ok = updateItem(d, "a", { name: "Hello", size: 10 });
  assert.equal(ok.items[0].name, "Hello");
  assert.equal(ok.items[0].size, 10);
});

test("duplicate puts each copy right after its source", () => {
  const r = duplicateItems(sampleDoc(), ["a", "c"]);
  assert.deepEqual(
    r.doc.items.map((i) => i.name),
    ["Welcome", "Welcome 2", "Check ridge profiles", "Export height field", "Export height field 2", "Logo"],
  );
  assert.equal(r.ids.length, 2);
});

test("remove and move", () => {
  const d = removeItems(sampleDoc(), ["b", "d"]);
  assert.deepEqual(d.items.map((i) => i.id), ["a", "c"]);
  const m = moveItem(sampleDoc(), "a", 99);
  assert.deepEqual(m.items.map((i) => i.id), ["b", "c", "d", "a"]);
  assert.equal(moveItem(m, "zz", 0), m);
});

test("retain unknown project, terrain, node and layer metadata", () => {
  const input={...sampleDoc(),studio:{id:7},terrain:{...defaults,units:"m"},
    graph:{output:0,origin:[1,2],nodes:[{op:"stackYL",amount:80,stamp:9,
      layers:[{op:"thermal",amount:5,tag:"hill"}]}]}};
  assert.deepEqual(DocSchema.parse(input),input);
});
