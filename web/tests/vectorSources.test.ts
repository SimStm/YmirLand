import assert from "node:assert/strict";
import test from "node:test";
import { afterMain, chooseVector, fallbacksFor, vectorChoices, type VectorSource } from "../src/vectorSources.ts";

test("the fallback can be removed and added back", () => {
  assert.deepEqual(chooseVector(["osm", "overture"], 1, ""), ["osm"]);
  assert.deepEqual(chooseVector(["osm"], 1, "overture"), ["osm", "overture"]);
  assert.deepEqual(chooseVector(["osm"], 0, ""), ["osm"]); // never empty
});

test("choosing a fallback as the main source swaps them", () => {
  assert.deepEqual(chooseVector(["osm", "overture"], 0, "overture"), ["overture", "osm"]);
  assert.deepEqual(chooseVector(["osm"], 0, "overture"), ["overture"]);
});

test("several fallbacks keep their order and never repeat", () => {
  const all = ["osm", "overture", "third"] as VectorSource[];
  const [, , third] = all;
  assert.deepEqual(chooseVector(["osm", "overture"], 2, third), all);
  assert.deepEqual(chooseVector(all, 1, third), ["osm", third, "overture"]);
  assert.deepEqual(vectorChoices(all, 1, all), ["overture", third]);
  assert.deepEqual(vectorChoices(all, 0, all), all);
});

test("relief and image fallbacks leave out the main source and the ones that cannot answer", () => {
  const usable = (id: string) => id !== "naip";
  assert.deepEqual(fallbacksFor("terrarium", ["terrarium", "copernicus"], usable), ["copernicus"]);
  assert.deepEqual(fallbacksFor("ahn", ["terrarium", "copernicus"], usable), ["terrarium", "copernicus"]);
  assert.deepEqual(fallbacksFor("eox", ["naip", "sentinel2", "sentinel2"], usable), ["sentinel2"]);
});

test("a fallback that becomes the main source trades places with it", () => {
  assert.deepEqual(afterMain(["copernicus"], "terrarium", "copernicus"), ["terrarium"]);
  assert.deepEqual(afterMain(["terrarium", "copernicus"], "terrarium", "copernicus"), ["terrarium", "copernicus"]);
  assert.deepEqual(afterMain([], "terrarium", "ahn"), []);
});
