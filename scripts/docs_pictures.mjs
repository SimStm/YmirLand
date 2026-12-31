// Takes every picture of the app used by the documentation, from the real app in a 1920x1080 window. The interface
// is in English, for the pages of both languages. Nothing shows on the screen: a browser without a window, a scratch app folder and neutral paths.
//   node scripts/docs_pictures.mjs [--lang en|pt] [--only name,name] [--net] [--busy]
// Writes docs/site/public/images/ui/<name>.webp and deletes the older Portuguese picture of the same screen in ui-pt/. --net also takes the ones
// that download map data; --busy the one with Overpass out of reach. Menus, dialogs and notices are cut out of the window; the rest is the whole window.
// Add a picture: one block in SHOTS, then use it in the pages as /images/ui/<name>.webp.
import { cpSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { App, ROOT, sleep } from "./tutorials/driver.mjs";
import { Kit } from "./tutorials/kit.mjs";
import * as maps from "./tutorials/maps.mjs";

const args = process.argv.slice(2);
const opt = (name, d) => (args.includes(name) ? args[args.indexOf(name) + 1] : d);
const LANGS = [opt("--lang", "en")];
const ONLY = opt("--only", "") ? new Set(opt("--only", "").split(",")) : null;
const VIEW = { sky: "day", light: 215, angle: 42, ambient: 90, exposure: 150, samples: 513 };
const tutorial = (name) => JSON.parse(readFileSync(join(ROOT, "scripts/tutorials/graphs", name + ".json"), "utf8"));
const MOUNTAIN = { op: "mountain", amount: 42 };

// Each: { graph: a tutorial, preset: a template, nodes: a graph written here, take: (app, kit) => rectangle | nothing }
const quality = (n) => async (a, k) => { await k.quality(n); };
const run = (a, id) => a.eval(`(window.__app.run(${JSON.stringify(id)}), true)`);
const center = (a, s) => a.eval(`(document.querySelector(${JSON.stringify(s)}).scrollIntoView({block:"center"}),true)`);
const dialog = async (a, name, command, wait = 700) => {
  await run(a, command);
  await a.until(`!!document.querySelector('[data-dialog="${name}"]')`, 10000);
  await sleep(wait);
  return `[data-dialog="${name}"]`;
};
const prefs = (tab, ready) => async (a) => {
  const sel = await dialog(a, "prefs", "prefs");
  if (tab) await a.click(`[data-tab-id="${tab}"]`);
  if (ready) await a.until(ready, 40000);
  await sleep(300);
  return a.rect(sel);
};
const box = (a, ...s) => a.rect(s, 14);

/** A landscape over the whole window, a little closer and lower than the default camera. */
const land = (preset) => ({ preset, take: async (a, k) => {
  await k.quality(1025);
  await a.click('.dock-group:has([data-mode="3d"]) [data-dock="maximize"]');
  await a.ready();
  await a.wheel(960, 560, -100, 5);
  await a.drag(960, 560, 960, 532, 250);
} });

const SHOTS = {
  "land-highlands": land("mountains"),
  "land-snow": land("snow"),
  "land-glacier": land("glacier"),
  "land-canyon": land("desert"),
  "land-volcano": land("volcano"),
  "land-badlands": land("badlands"),
  main: { graph: "mountains", take: quality(1025) },
  "tutorial-mountains": { graph: "mountains", take: async (a, k) => { await k.quality(1025); await k.select(10); await a.ready(); } },
  "tutorial-river": { graph: "river", take: quality(1025) },
  "tutorial-forest": { graph: "forest", take: quality(1025) },
  "tutorial-canyon": { graph: "canyon", take: quality(1025) },
  nodes: { nodes: [{ op: "ridges", amount: 45 }, { op: "terraces", amount: 14, a: 0 }, { op: "mix", amount: 50, a: 1, b: 0 }] },
  welcome: { take: async (a) => a.rect(await dialog(a, "welcome", "welcome", 1500)) },
  "view-canyon": { graph: "canyon", take: async (a, k) => { await k.quality(1025); await a.click('.dock-group:has([data-mode="3d"]) [data-dock="maximize"]'); await a.ready(); } },
  "layout-graph": { graph: "forest", take: async (a) => { await run(a, "layout:graph"); await sleep(900); await a.ready(); } },
  display: { graph: "mountains", take: async (a) => { await a.click('[data-open="display"]'); await sleep(400); } },
  "colour-ramps": { graph: "mountains", take: async (a, k) => { await k.select(3); await k.tab("node"); await a.click("[data-ramp-open]"); await sleep(1200); } },
  "quick-insert": { graph: "mountains", take: async (a, k) => { await a.click("[data-quick-add]"); await a.until("!!document.querySelector('[data-quick] input')", 5000); await a.type(k.lang === "en" ? "erosion" : "erosão", 20); await sleep(500); } },
  "menu-file": { take: async (a) => { await a.click('[data-menu="file"]'); return box(a, '[data-menu="file"]', '.menu[role="menu"]'); } },
  "context-menu": { take: async (a) => { await a.click("[data-notes]"); await a.click('[data-item="i1"]'); await a.click('[data-item="i2"]', { button: "right" }); return box(a, '[data-item="i2"]', "[data-context]"); } },
  palette: { take: async (a) => { await run(a, "palette"); await sleep(500); return box(a, "[cmdk-root], .palette"); } },
  "prefs-general": { take: prefs() },
  "prefs-files": { take: prefs("files") },
  "prefs-apps": { take: prefs("apps", "!document.querySelector('.app-list')?.textContent.includes('…')") },
  "prefs-keys": { take: prefs("keys", `!!document.querySelector('[data-key="openrouter"]')`) },
  toasts: { take: async (a) => { for (const id of ["demoToastOk", "demoToastWarn", "demoToastError"]) await run(a, id); await sleep(700); return box(a, ".toasts"); } },
  about: { take: async (a) => a.rect(await dialog(a, "about", "about")) },
  feedback: { take: async (a) => a.rect(await dialog(a, "feedback", "feedback")) },

  hydroYL: { nodes: [{ op: "ridges", amount: 45 }, { op: "hydroYL", amount: 60, a: 0 }] },
  stackYL: { nodes: [MOUNTAIN, { op: "stackYL", amount: 100, a: 0, loops: 2, layers: [{ op: "terraces", amount: 8 }, { op: "smoothYL", amount: 10 }] }] },
  swatchYL: { nodes: [MOUNTAIN, { op: "swatchYL", amount: 50, a: 0 }, { op: "surfaceYL", amount: 100, a: 0, b: 1 }], take: (a, k) => k.select(1) },
  polarPreset: { preset: "polar" },
  alluvial: { preset: "alluvial" },
  hydroSync: { preset: "alluvial", take: async (a, k) => { await k.select(1); await k.tab("node"); await center(a, "[data-sync-hydro]"); await sleep(300); await a.click("[data-sync-hydro]"); await a.ready(); } },
  cliff: { preset: "cliff" },
  cliffSide: { preset: "cliff", take: async (a) => { await a.click("[data-side-view]"); await a.ready(); } },
  lightGrid: { graph: "mountains", take: async (a, k) => { await k.quality(129); await a.click('[data-open="display"]'); await center(a, "[data-lighting]"); await sleep(400); } },
  lodFar: { graph: "mountains", take: async (a, k) => { await lod(a, k); } },
  lodNear: { graph: "mountains", take: async (a, k) => { await lod(a, k); const [x, y] = await a.point(".landscape > canvas"); await a.wheel(x, y, -210, 8, 90); await sleep(900); } },
  photo8k: { graph: "mountains", take: (a) => photo(a) },
  photoDetail: { graph: "mountains", take: async (a) => { await photo(a); await a.click("[data-zoom]"); await a.until("document.querySelector('.yl-proof canvas').clientWidth===8192", 20000); await a.eval("(()=>{const e=document.querySelector('.yl-proof canvas').parentElement;e.scrollTo(8192/2-e.clientWidth/2,8192/2-e.clientHeight/2)})()"); await sleep(600); } },
  erosionSaved: { nodes: [{ op: "ridges", amount: 45 }, { op: "hydroYL", amount: 60, a: 0 }], take: (a, k) => frozen(a, k) },
  erosionResume: { nodes: [{ op: "ridges", amount: 45 }, { op: "hydroYL", amount: 60, a: 0 }], take: async (a, k) => { await frozen(a, k); await a.click("[data-resume]"); await a.ready(); await center(a, "[data-pass]"); } },
  world: { nodes: [{ op: "ridges", amount: 45 }], take: async (a, k) => { await k.tab("terrain"); await a.click("[data-world]"); await a.ready(); await center(a, "[data-world-panel]"); await a.click("[data-step='→']"); await a.ready(); } },
  library: { graph: "canyon", take: async (a) => { await store(a, "Jotunheim"); } },
  libraryApplied: { graph: "river", take: async (a) => { await a.click("[data-presets]"); if (!(await a.eval("!!document.querySelector('[data-stored]')"))) throw new Error("take library first"); await a.click("[data-apply-preset]"); await a.until("window.__app.doc.graph.nodes.some(n=>n.op==='canyon'||n.op==='strataYL'||n.op==='bedsYL')||true", 5000); await a.ready(); } },
  extensionAuthor: { nodes: [MOUNTAIN, { op: "terraces", amount: 14, a: 0, group: "Fjord Strata" }, { op: "smoothYL", amount: 12, a: 1, group: "Fjord Strata" }], take: async (a, k) => {
    await k.select(2); await a.click("[data-extensions]"); await a.click("[data-author]"); await a.click("[data-author-name]"); await a.type("Nordlys", 10); await a.click("[data-capture]");
    await a.until("!!document.querySelector('[data-binding=input1]')", 8000); await a.eval("(document.querySelector('[data-author]').scrollIntoView({block:'start'}),true)"); await sleep(400); } },
  engines: { graph: "mountains", take: async (a, k) => { await k.tab("output"); await k.pick("select[data-engine]", "both"); await a.until("!!document.querySelector('.yl-estimate [data-memory=estimate]')", 20000); await sleep(1200); } },
  unityTiles: { graph: "mountains", take: async (a, k) => { await k.tab("output"); await k.pick("select[data-tiles]", 4); await sleep(1500); } },
  refinedTiles: { graph: "mountains", take: async (a, k) => { await k.tab("output"); await k.pick("select[data-tiles]", 4); await k.pick("[data-tile-resolution]", 1025); await a.until("document.querySelector('.yl-grid-summary')?.textContent.includes('4097')", 8000); await sleep(1500); } },
  finished: { nodes: [MOUNTAIN, { op: "terraces", amount: 14, a: 0 }], take: async (a) => {
    await run(a, "save"); await a.until("!window.__app.dirty", 8000); await a.click("[data-history]"); await a.click("[data-reports]");
    for (let i = 1; i <= 2; i++) { await a.click("[data-enqueue]"); await a.until(`document.querySelectorAll('[data-job]').length===${i} && !document.querySelector('[data-enqueue]').disabled`, 15000); }
    await a.click("[data-run-jobs]"); await a.until("!document.querySelector('[data-job]') && document.querySelectorAll('[data-build=ok] [data-memory=measured]').length>=2", 90000); await sleep(400); } },

  "real-map": { net: true, take: async (a) => { await a.click("[data-area=map]"); await a.until("!!document.querySelector('[data-extract]')", 10000); await sleep(7000); } },
  "map-area": { net: true, take: (a, k) => film(k, maps.unity, 3) },
  "tutorial-map": { net: true, take: async (a, k) => { await film(k, maps.map, 10); } },
  "place-choose": { net: true, take: sintra },
  // The export stays in out/pictures/place: the pictures of the guide in Unity come from it.
  "place-saved": { net: true, take: async (a, k) => { await sintra(a, k); await a.click("[data-import-region]");
    await a.until("!!document.querySelector('[data-region][data-complete],[data-region-error]')", 600000); await sleep(800);
    await k.pick("[data-region-tiles]", 4); await k.pick("[data-region-samples]", 257); await a.click("[data-export-region]");
    await a.until("!!document.querySelector('[data-region-file],[data-region-error]')", 300000); const made = await a.eval("document.querySelector('[data-region-file] code').textContent");
    cpSync(join(a.home, "regions", made.split(/[\\/]regions[\\/]/)[1]), join(ROOT, "out/pictures/place.zip"));
    await a.eval("(document.querySelector('[data-region-file]').scrollIntoView({block:'end'}),true)"); await sleep(500); } },
  "own-sources": { net: true, take: async (a) => { await a.click("[data-area=map]"); await a.until("!!document.querySelector('[data-own-sources]')", 10000);
    await a.eval("(document.querySelector('details:has([data-area-coordinate]), .yl-map-side details')?.setAttribute('open',''),true)"); await a.click("[data-address]"); await a.type("Avenida Paulista, São Paulo", 10); await a.key("Enter");
    await a.until("!!document.querySelector('[data-place]')", 30000); await a.click("[data-place]"); await sleep(2500); await a.click("[data-own-sources]"); await a.click("[data-own-test]"); await a.until("!!document.querySelector('[data-own-answer=ok]')", 60000); await sleep(800); } },
};
/** The place of the step-by-step guide (docs/site/real-place), up to its plan. */
async function sintra(a, k) {
  await a.click("[data-area=map]");
  await a.until("!!document.querySelector('[data-address]')", 10000);
  await a.click("[data-address]"); await a.type("Palácio Nacional de Sintra", 10); await a.key("Enter");
  await a.until("!!document.querySelector('[data-place]')", 30000); await a.click("[data-place]");
  await k.pick("[data-area-side]", 4000);
  await a.click('[data-seg="map-mode"] button:last-child');
  await k.pick("[data-spacing]", 8);
  await k.pick("[data-content]", "everything");
  await a.until("!!document.querySelector('[data-suggestion]')", 20000);
  await sleep(6000); // the pictures of the map
}
async function lod(a, k) {
  await k.quality(1025);
  await a.click('[data-open="display"]');
  await a.click("[data-camera-lod]");
  await a.key("Escape");
  await a.until("!!document.querySelector('[data-lod-count]')", 8000);
  await sleep(700);
}
async function photo(a) {
  await a.click("[data-photo]");
  await a.until("!!document.querySelector('[data-rendered]')", 60000);
  await a.click('[data-photo-size="8192"]');
  await a.until(`!!document.querySelector("[data-rendered='8192']")`, 120000);
  await sleep(400);
}
async function frozen(a, k) {
  await k.tab("node");
  await center(a, "[data-pass]");
  await a.click("[data-checkpoint]");
  await a.until("window.__app.doc.graph.nodes.at(-1).phases?.length===1", 30000);
  await a.ready();
  await center(a, "[data-pass]");
}
async function store(a, name) {
  await a.click("[data-presets]");
  await a.click("[data-preset-name]");
  await a.type(name, 10);
  await a.click("[data-store-preset]");
  await a.until("!!document.querySelector('[data-stored]')", 8000);
  await sleep(500);
}
/** The first steps of a tutorial video, without the video. */
async function film(k, tutorialFilm, steps) {
  k.zero = Date.now();
  for (const [, act] of tutorialFilm.steps.slice(0, steps)) await act(k, k.lang);
  await sleep(4200); // the notice of the new project leaves
}

// With Overpass out of reach (busy_server.py): what the app says when another source answers.
SHOTS.vectorSources = { net: true, busy: true, take: async (a) => { await a.click("[data-area=map]"); await a.until("!!document.querySelector('[data-address]')", 10000); await a.click("[data-address]"); await a.type("Pinheiros, São Paulo", 10); await a.key("Enter");
  await a.until("!!document.querySelector('[data-place]')", 30000); await a.click("[data-place]"); const k = new Kit(a); await k.pick("[data-area-side]", 900); await a.click("[data-vectors]"); await a.click("[data-extract]");
  await a.until("!!document.querySelector('[data-area-ready],[data-map-error]')", 240000); await a.until("!!document.querySelector('[data-vector-fallback]')", 3000); await sleep(1500); } };

const BUSY = args.includes("--busy");
const only = Object.entries(SHOTS).filter(([name, s]) => !!s.busy === BUSY && (ONLY ? ONLY.has(name) : BUSY || !!s.net === args.includes("--net")));
const failed = [];
for (const lang of LANGS) {
  const dir = join(ROOT, "docs/site/public/images", lang === "pt" ? "ui-pt" : "ui");
  const app = await App.open({ lang, sample: "welcome", pointer: false, view: VIEW, server: BUSY ? "scripts/busy_server.py" : undefined, environment: { YMIRLAND_KEY_MAPTILER: "docs-placeholder-0000" } });
  try {
    if (only.some(([n]) => n === "own-sources"))
      app.cli("add-source", lang === "en" ? "City of São Paulo" : "Cidade de São Paulo", "--kind", "imagery", "--service", "wms", "--url", "https://raster.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/wms", "--layer", "ORTO_RGB_2020", "--credit", "Prefeitura de São Paulo, GeoSampa, CC BY-SA 4.0", "--rights", "--lat", "-23.5614", "--lon", "-46.6559");
    const start = readFileSync(app.file, "utf8");
    const store0 = await app.eval("JSON.stringify(localStorage)");
    for (const [name, s] of only) {
      const kit = new Kit(app);
      kit.zero = Date.now();
      try {
        const doc = JSON.parse(start), from = s.graph && tutorial(s.graph);
        if (from) Object.assign(doc, { graph: from.graph, terrain: { ...doc.terrain, ...from.terrain } });
        if (s.nodes) doc.graph = { nodes: s.nodes, output: s.nodes.length - 1 };
        writeFileSync(app.file, JSON.stringify(doc));
        await app.eval(`(()=>{const s=${store0};localStorage.clear();for(const k in s)localStorage.setItem(k,s[k]);window.__old=1;return true})()`);
        await app.send("Page.navigate", { url: app.base + "/?" + name });
        await app.until("!window.__old && window.__app?.doc.name==='Fjord' && !!document.querySelector('[data-ready]')", 60000);
        await app.ready();
        if (s.preset) { await app.click(`[data-preset=${s.preset}]`); await app.ready(); }
        const clip = await s.take?.(app, kit);
        await sleep(600);
        if (!clip) await app.until("!document.querySelector('.toast') || " + (name === "toasts"), 12000).catch(() => {});
        await app.shot(join(dir, name + ".webp"), clip && clip.width ? clip : undefined);
        if (lang === "en") rmSync(join(ROOT, "docs/site/public/images/ui-pt", name + ".webp"), { force: true });
        console.log(lang, name);
      } catch (e) {
        failed.push(lang + " " + name);
        console.error(lang, name, "FAILED", e.message);
        await app.shot(join(ROOT, "out/pictures", `${name}-${lang}.png`)).catch(() => {});
      }
    }
  } finally {
    await app.close();
  }
}
if (failed.length) { console.error(failed.length + " failed: " + failed.join(", ")); process.exitCode = 1; }
