import assert from "node:assert/strict";
import { test } from "node:test";
import { areaOf, bestZoom, boxAround, latAt, lonAt, sideMetres, sizeOf, squareArea, tilesAt, worldX, worldY } from "../src/mercator.ts";

test("world coordinates go there and back", () => {
  for (const [lat, lon] of [[0, 0], [-22.95, -43.18], [64.1, 21.3]]) {
    assert.ok(Math.abs(latAt(worldY(lat)) - lat) < 1e-9);
    assert.ok(Math.abs(lonAt(worldX(lon)) - lon) < 1e-9);
  }
});

test("a box around a point has the side asked for and is square", () => {
  const b = boxAround(-22.95, -43.18, 3000);
  assert.ok(Math.abs(sideMetres(b) - 3000) < 2);
  assert.ok(Math.abs(worldX(b.east) - worldX(b.west) - (worldY(b.south) - worldY(b.north))) < 1e-12);
});

test("an uneven area grows to a square around its middle", () => {
  const b = squareArea({ south: -23.56, west: -46.64, north: -23.55, east: -46.62 });
  assert.ok(Math.abs(worldX(b.east) - worldX(b.west) - (worldY(b.south) - worldY(b.north))) < 1e-12);
  assert.equal(b.west, -46.64);
  assert.ok(b.south < -23.56 && b.north > -23.55);
});

test("the automatic zoom stays inside the tile limit and the source", () => {
  const small = boxAround(-22.95, -43.18, 800);
  const large = boxAround(-22.95, -43.18, 60000);
  assert.equal(bestZoom(small, 15), 15);
  assert.ok(bestZoom(large, 15) < 13);
  assert.ok(tilesAt(large, bestZoom(large, 15)) <= 16);
  assert.ok(tilesAt(large, bestZoom(large, 15) + 1) > 16);
});

test("a size says the sides and the area, in the numbers of the language", () => {
  assert.deepEqual(sizeOf(68210, "en"), { sides: "68.21 × 68.21 km", area: "4,653 km²" });
  assert.deepEqual(sizeOf(68210, "pt"), { sides: "68,21 × 68,21 km", area: "4.653 km²" });
  assert.deepEqual(sizeOf(1500, "en"), { sides: "1.50 × 1.50 km", area: "2.3 km²" });
  assert.deepEqual(sizeOf(300, "en"), { sides: "0.30 × 0.30 km", area: "0.09 km²" });
  assert.deepEqual(sizeOf(1647900, "en"), { sides: "1,647.9 × 1,647.9 km", area: "2,715,574 km²" });
});

test("an area alone reads like the area of a size", () => {
  assert.equal(areaOf(1548.567, "pt"), "1.549 km²");
  assert.equal(areaOf(0.0421, "en"), "0.042 km²");
});
