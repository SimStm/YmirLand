#!/usr/bin/env node
// Records the tutorial videos of the documentation: the real app, driven step by step, in English and Portuguese.
//
//   node scripts/tutorials/record.mjs --only mountains,river --lang en|pt|both --rehearse   # no recording: one picture per step
//   node scripts/tutorials/record.mjs --only mountains --lang en --obs <demo_capture.py>    # records the window with OBS
//
// Writes out/tutorials/<name>-<lang>.mp4 (raw) and .json (steps and times). edit.py makes the timelapse and subtitles.
import { spawnSync } from "node:child_process";
import { existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { App, ROOT, sleep } from "./driver.mjs";
import { Kit } from "./kit.mjs";
import * as terrains from "./terrains.mjs";
import * as maps from "./maps.mjs";

const args = process.argv.slice(2);
const opt = (name, def) => (args.includes(name) ? args[args.indexOf(name) + 1] : def);
const ALL = { ...terrains, ...maps };
const names = opt("--only", Object.keys(ALL).join(",")).split(",");
const langs = { en: ["en"], pt: ["pt"], both: ["en", "pt"] }[opt("--lang", "both")];
const obs = opt("--obs", "");
const rehearse = args.includes("--rehearse");
const OUT = join(ROOT, "out", "tutorials");
mkdirSync(OUT, { recursive: true });

function capture(...a) {
  const r = spawnSync(process.platform === "win32" ? "python" : "python3", [obs, ...a, "--json"], { encoding: "utf8", windowsHide: true });
  const out = JSON.parse(r.stdout || "{}");
  if (r.status !== 0) throw new Error("demo_capture " + a[0] + ": " + r.stdout + r.stderr);
  return out;
}

for (const name of names) for (const lang of langs) {
  const film = ALL[name], id = `${name}-${lang}`, began = Date.now();
  if (!rehearse && !obs) throw new Error("--rehearse or --obs <path of demo_capture.py>");
  const app = await App.open({ lang, window: !rehearse, project: film.project ?? "Fjord", view: film.view, prefs: film.prefs, network: film.network });
  const t = new Kit(app);
  let recording = false;
  try {
    const say = (text) => text.replace(/\{(\w+)\}/g, (_, k) => t.w(k));
    await t.card(film.title[lang], film.sub[lang], lang === "en" ? "Timelapse tutorial" : "Tutorial em timelapse");
    if (!rehearse) {
      const file = join(OUT, id + ".raw.mp4");
      const r = capture("start", "--target", "build", "--title", app.windowTitle, "--resolution", app.frame.join("x"), "--audio", "none", "--launch-obs", "--output", file, "--overwrite", "--no-restore-window");
      recording = true;
      if (r.capture_check?.status && r.capture_check.status !== "ok") console.log("check", JSON.stringify(r.capture_check));
      await sleep(600);
    }
    // One black moment marks the zero of the log inside the recording.
    await app.eval(`(document.body.insertAdjacentHTML("beforeend",'<div id="tutorial-zero" style="position:fixed;inset:0;background:#000;z-index:2147483647"></div>'),true)`);
    await sleep(700);
    await app.eval(`(document.getElementById("tutorial-zero").remove(),new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))`);
    t.zero = Date.now();
    t.log.push({ at: 0, kind: "title" });
    await sleep(1600);
    await t.uncard();
    for (const [i, [caption, run]] of film.steps.entries()) {
      t.step({ text: say(caption[lang]) });
      await run(t, lang);
      if (rehearse) { await app.shot(join(OUT, "rehearse", `${id}-${String(i + 1).padStart(2, "0")}.png`)); console.log(id, i + 1, ((Date.now() - t.zero) / 1000).toFixed(1)); }
    }
    t.log.push({ at: Date.now() - t.zero, kind: "outro" });
    await t.card(lang === "en" ? "Guide and projects" : "Guia e projetos", "forge.sims.dev.br", film.title[lang]);
    await sleep(2200);
    t.mark("end");
    await sleep(500);
    if (film.after) await film.after(t, lang);
    writeFileSync(join(OUT, id + ".json"), JSON.stringify({ name, lang, title: film.title[lang], description: film.sub[lang], width: app.width, height: app.height, crop: app.crop, log: t.log }, null, 1));
    const doc = await t.graph("");
    writeFileSync(join(OUT, id + ".graph.json"), JSON.stringify({ terrain: await app.eval("window.__app.doc.terrain"), graph: doc && { ...doc, nodes: doc.nodes.map(({ image, ...n }) => n) } }));
  } catch (e) {
    console.error(id, "step", t.log.filter((x) => x.kind === "step").length, e.message);
    await app.shot(join(OUT, "rehearse", `${id}-error.png`)).catch(() => {});
    process.exitCode = 1;
  } finally {
    if (recording) { const r = capture("stop"); console.log(r.output, JSON.stringify(r.warnings ?? [])); }
    await app.close();
  }
  console.log(id, "done in", ((Date.now() - began) / 1000).toFixed(0) + "s");
}
