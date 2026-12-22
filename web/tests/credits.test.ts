import assert from "node:assert/strict";
import test from "node:test";
import { creditLines } from "../src/credits.ts";

const area=(...credits:string[])=>JSON.stringify({zoom:16,credits});

test("the view names the sources that were used, once, without links", () => {
  const dop=area("Bayern DOP40, CC BY 4.0 https://geodaten.bayern.de","Bayern DGM1, CC BY 4.0 https://geodaten.bayern.de/x");
  assert.deepEqual(creditLines([dop,dop,undefined]),["Bayern DOP40, CC BY 4.0","Bayern DGM1, CC BY 4.0"]);
});

test("many sources still fit two lines and none is lost", () => {
  const names=["Photo A","Photo B","Relief C","Relief D","Vectors E"];
  const lines=creditLines([area(...names)]);
  assert.equal(lines.length,2);
  assert.deepEqual(lines.join(" · ").split(" · "),names);
});

test("text that is not metadata is kept, and nothing gives no lines", () => {
  assert.deepEqual(creditLines(["My survey 2024"]),["My survey 2024"]);
  assert.deepEqual(creditLines([undefined,""]),[]);
});
