#!/usr/bin/env node
// Screenshots of the app for the documentation site: drives the system Edge or Chrome headless through the DevTools
// protocol (Node's built-in WebSocket, no npm package), as AskrGarden's docs_screenshots.mjs does.
//
//   node scripts/docs_screenshots.mjs [--lang en|pt|both] [--only name,name]
//
// Writes docs/site/public/images/ui/<name>.png (English) and docs/site/public/images/ui-pt/<name>.png (Portuguese;
// the Portuguese pages use them, scripts/prepare.mjs). Needs web/dist (npm run build in web/) and .venv. The app
// folder and the Forge app registry are scratch folders under .cache/, so your own Documents/<App> is never touched,
// and every path of this computer is replaced by a neutral one in the pictures.
// Add a picture: one block in SHOTS below, then reference it in the pages as /images/ui/<name>.png.
import { spawn, spawnSync } from "node:child_process";
import { readFileSync, existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import net from "node:net";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SLUG = "ymirland";
const NAME = "YmirLand";
const args = process.argv.slice(2);
const opt = (name, def) => (args.includes(name) ? args[args.indexOf(name) + 1] : def);
const LANGS = { en: ["en"], pt: ["pt"], both: ["en", "pt"] }[opt("--lang", "both")];
const ONLY = opt("--only", "") ? new Set(opt("--only", "").split(",")) : null;
const PY = process.platform === "win32" ? join(ROOT, ".venv", "Scripts", "python.exe") : join(ROOT, ".venv", "bin", "python");
const SCRATCH = join(ROOT, ".cache", "docs-shots");
const HOME = join(SCRATCH, "home");
const slash = (p) => p.replace(/\\/g, "/");
const gallery = args.includes("--gallery");
const W = gallery ? 1600 : 1440;
const H = gallery ? 990 : 860;

const BROWSERS = [
  process.env.FORGE_BROWSER,
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/microsoft-edge",
].filter(Boolean);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function freePort() {
  return new Promise((res) => {
    const s = net.createServer().listen(0, "127.0.0.1", () => {
      const p = s.address().port;
      s.close(() => res(p));
    });
  });
}

async function waitHttp(url, ms = 20000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    try {
      const r = await fetch(url);
      if (r.ok) return r;
    } catch {}
    await sleep(150);
  }
  throw new Error(`timeout waiting for ${url}`);
}

class Cdp {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      // "leave the page?" (unsaved changes) would block a navigation for ever in a headless browser
      if (msg.method === "Page.javascriptDialogOpening") this.send("Page.handleJavaScriptDialog", { accept: true }).catch(() => {});
      const p = this.pending.get(msg.id);
      if (p) {
        this.pending.delete(msg.id);
        msg.error ? p.reject(new Error(msg.error.message)) : p.resolve(msg.result);
      }
    });
  }
  static async open(url) {
    const ws = new WebSocket(url);
    await new Promise((res, rej) => {
      ws.addEventListener("open", res, { once: true });
      ws.addEventListener("error", rej, { once: true });
    });
    return new Cdp(ws);
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
  }
  async eval(expr) {
    const r = await this.send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  }
  /** Opens where a group of settings lives: "display" (the card of the view) or a tab of Properties: "node",
   * "terrain", "output". */
  async show(place) {
    if (place === "display") {
      if (!(await this.eval("!!document.querySelector('[data-display]')"))) await this.click('[data-open="display"]');
      await this.until("!!document.querySelector('[data-display]')", 5000, "display card");
    } else {
      if (await this.eval("!!document.querySelector('[data-display]')")) await this.key("Escape");
      await this.click(`[data-seg="props"] [data-value="${place}"]`);
    }
    await sleep(200);
  }
  async point(selector) {
    const pt = await this.eval(`(() => { const el = document.querySelector(${JSON.stringify(selector)}); if (!el) return null;
      if (!el.closest(".react-flow")) el.scrollIntoView({ block: "center", inline: "center" });
      const r = el.getBoundingClientRect(); return [r.x + r.width / 2, r.y + Math.min(r.height / 2, 10)]; })()`);
    if (!pt) throw new Error(`no element ${selector}`);
    return pt;
  }
  async click(selector, button = "left") {
    const [x, y] = await this.point(selector);
    await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
    for (const type of ["mousePressed", "mouseReleased"]) {
      await this.send("Input.dispatchMouseEvent", { type, x, y, button, clickCount: 1, buttons: button === "right" ? 2 : 1 });
    }
    await sleep(250);
  }
  async hover(selector) {
    const [x, y] = await this.point(selector);
    await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y });
    await sleep(250);
  }
  async key(key, code = key, vk = { Escape: 27 }[key]) {
    for (const type of ["rawKeyDown", "keyUp"]) await this.send("Input.dispatchKeyEvent", { type, key, code, windowsVirtualKeyCode: vk });
    await sleep(200);
  }
  async until(expr, ms = 20000, what = expr) {
    const end = Date.now() + ms * 4; // a busy computer is slow, not broken
    while (Date.now() < end) {
      const v = await this.eval(expr).catch(() => undefined);
      if (v) return v;
      await sleep(100);
    }
    throw new Error(`timeout: ${what}`);
  }
  /** Rectangle around every element matching the selectors, grown by `pad` and kept inside the page. */
  async rect(selectors, pad = 12) {
    const r = await this.eval(`(() => { let b = null;
      for (const s of ${JSON.stringify([selectors].flat())}) for (const el of document.querySelectorAll(s)) {
        const q = el.getBoundingClientRect(); if (!q.width) continue;
        b = b ? { l: Math.min(b.l, q.left), t: Math.min(b.t, q.top), r: Math.max(b.r, q.right), btm: Math.max(b.btm, q.bottom) }
              : { l: q.left, t: q.top, r: q.right, btm: q.bottom }; }
      return b; })()`);
    if (!r) throw new Error(`no element ${selectors}`);
    const x = Math.max(0, r.l - pad);
    const y = Math.max(0, r.t - pad);
    return { x, y, width: Math.min(W - x, r.r - r.l + 2 * pad), height: Math.min(H - y, r.btm - r.t + 2 * pad) };
  }
  close() {
    this.ws.close();
  }
  async shot(dir, name, clip) {
    // neutral paths: the scratch app folder becomes Documents/<App>, this computer's user folder C:/Users/you
    const home = slash(homedir());
    await this.eval(`(() => { const swap = (v) => v.split(${JSON.stringify(slash(HOME))}).join("C:/Users/you/Documents/${NAME}")
        .split(${JSON.stringify(home)}).join("C:/Users/you").split(${JSON.stringify(home.replace(/\//g, "\\\\"))}).join("C:\\\\Users\\\\you");
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      for (let n = w.nextNode(); n; n = w.nextNode()) n.nodeValue = swap(n.nodeValue);
      for (const el of document.querySelectorAll("input")) el.value = swap(el.value); })()`);
    const shot = await this.send("Page.captureScreenshot", { format: "png", ...(clip ? { clip: { ...clip, scale: 1 } } : {}) });
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, `${name}.png`), Buffer.from(shot.data, "base64"));
    console.log(`wrote ${slash(join(dir, name)).replace(slash(ROOT) + "/", "")}.png`);
  }
}

// ---- the pictures -------------------------------------------------------------------------------------------------
// Each: name -> async (cdp, run, dialog) => clip (or undefined for the whole window). The app starts on the project
// "Fjord" (a copy of the welcome sample) with the item "Welcome" selected.
const SHOTS = {
  main: async () => undefined,
  nodes: async (cdp) => {
    await cdp.eval('document.querySelector("[data-op=terraces]").scrollIntoView({block:"center"})');
    await cdp.click('[data-op="terraces"]');
    await cdp.click('[data-op="mix"]');
    await cdp.until("window.__app.selected === 3", 5000, "mix selected");
    await cdp.eval("(()=>{const el=document.querySelector('[data-port=b]');el.value='0';el.dispatchEvent(new Event('change',{bubbles:true}))})()");
    await cdp.until("window.__app.doc.graph.nodes[3].b === 0",5000,"original ridges on B");
  },
  welcome: async (cdp, run, dialog) => cdp.rect(await dialog("welcome", "welcome", 1200)),
  "layout-graph": async (cdp, run) => {
    await run("layout:graph");
    await sleep(1500);
  },
  display: async (cdp) => {
    await cdp.show("display");
    return undefined;
  },
  "colour-ramps": async (cdp) => {
    await cdp.click('[data-preset="mountains"]');
    await cdp.until("window.__app.doc.graph.nodes.some((n) => n.op === 'rampYL')", 5000, "colour node");
    await sleep(1500);
    await cdp.click('[data-node="' + (await cdp.eval("window.__app.doc.graph.nodes.findIndex((n) => n.op === 'rampYL')")) + '"] header');
    await cdp.until("!!document.querySelector('[data-ramp-open]')", 5000, "colour ramp");
    await cdp.click("[data-ramp-open]");
    await sleep(1500);
  },
  // needs the internet: the world picture and the outlines come from the map services
  "real-map": async (cdp, run) => {
    await run("areaMap");
    await cdp.until("!!document.querySelector('[data-map-area] [data-extract]')", 8000, "map area");
    await sleep(6000);
  },
  "quick-insert": async (cdp) => {
    await cdp.click("[data-quick-add]");
    await cdp.until("!!document.querySelector('[data-quick] input')", 5000, "quick insert");
    await cdp.eval("document.querySelector('[data-quick] input').focus()");
    await cdp.send("Input.insertText", { text: "erosion" });
    await sleep(500);
    return cdp.rect(['[data-quick]', '[data-nodes]'], 8);
  },
  "menu-file": async (cdp) => {
    await cdp.click('[data-menu="file"]');
    return cdp.rect(['[data-menu="file"]', '.menu[role="menu"]'], 10);
  },
  "context-menu": async (cdp) => {
    await cdp.click('[data-item="i2"]', "right");
    return cdp.rect(['[data-item="i2"]', '[data-context]'], 14);
  },
  palette: async (cdp, run) => {
    await run("palette");
    await sleep(300);
    return cdp.rect(['[cmdk-root], .palette'], 14);
  },
  "open-project": async (cdp, run, dialog) => cdp.rect(await dialog("projects", "open", 900)),
  "prefs-general": async (cdp, run, dialog) => cdp.rect(await dialog("prefs", "prefs")),
  "prefs-files": async (cdp, run, dialog) => {
    const sel = await dialog("prefs", "prefs");
    await cdp.click('[data-tab-id="files"]');
    return cdp.rect(sel);
  },
  "prefs-apps": async (cdp, run, dialog) => {
    const sel = await dialog("prefs", "prefs");
    await cdp.click('[data-tab-id="apps"]');
    await cdp.until(`!document.querySelector('.app-list')?.textContent.includes('…')`, 30000, "apps listed");
    return cdp.rect(sel);
  },
  "prefs-keys": async (cdp, run, dialog) => {
    const sel = await dialog("prefs", "prefs");
    await cdp.click('[data-tab-id="keys"]');
    await cdp.until(`!!document.querySelector('[data-key="openrouter"]')`, 30000, "keys listed");
    return cdp.rect(sel);
  },
  toasts: async (cdp, run) => {
    for (const id of ["demoToastOk", "demoToastWarn", "demoToastError"]) await run(id);
    await sleep(500);
    return cdp.rect([".toasts"], 12);
  },
  about: async (cdp, run, dialog) => cdp.rect(await dialog("about", "about")),
  feedback: async (cdp, run, dialog) => cdp.rect(await dialog("feedback", "feedback")),
};

const FIXED_GRAPH = {
  nodes: [
    { op: "mountain", amount: 38 },
    { op: "thermal", a: 0, amount: 7 },
    { op: "altitudeYL", a: 1, amount: 45 },
    { op: "lutYL", a: 1, amount: 80 },
    { op: "surfaceYL", a: 1, b: 3, mask: 2, amount: 100 },
  ],
  output: 4,
};

async function main() {
  if (!existsSync(join(ROOT, "web", "dist", "index.html"))) throw new Error("web/dist missing: run npm run build in web/");
  const browser = BROWSERS.find((b) => existsSync(b));
  if (!browser) throw new Error("no Edge or Chrome found (set FORGE_BROWSER)");
  rmSync(SCRATCH, { recursive: true, force: true, maxRetries: 20, retryDelay: 500 }); // the browser of the last run may still be closing
  mkdirSync(SCRATCH, { recursive: true });
  // The app folder is a saved choice (a pointer file), not --home, so the App folder tab shows its buttons enabled.
  mkdirSync(join(SCRATCH, "pointer"), { recursive: true });
  writeFileSync(join(SCRATCH, "pointer", "location.json"), JSON.stringify({ home: slash(HOME) }));
  const env = { ...process.env, [`${SLUG.toUpperCase()}_CONFIG_DIR`]: join(SCRATCH, "pointer"), FORGE_APPS_DIR: join(SCRATCH, "registry") };
  delete env[`${SLUG.toUpperCase()}_HOME`];
  // Pictures never show a real key: one placeholder from the environment, no saved keys (the scratch home is empty).
  for (const p of ["MAPTILER", "OPENTOPOGRAPHY", "OPENROUTER"]) delete env[`${SLUG.toUpperCase()}_KEY_${p}`];
  env[`${SLUG.toUpperCase()}_KEY_MAPTILER`] = "docs-placeholder-0000";
  const cliRun = (...a) =>
    new Promise((res, rej) => {
      const p = spawn(PY, ["-m", SLUG, ...a], { cwd: ROOT, env, stdio: "ignore" });
      p.on("exit", (code) => (code === 0 ? res() : rej(new Error(`${a.join(" ")} failed`))));
    });
  await cliRun("new-project", "Fjord", "--sample", "welcome");

  const port = await freePort();
  const server = spawn(PY, [...(args.includes("--city")?["scripts/city_fixture.py"]:["-m", SLUG]), "serve", "--port", String(port)], { cwd: ROOT, env, stdio: "ignore" });
  const dport = await freePort();
  const chrome = spawn(
    browser,
    ["--headless=new", `--remote-debugging-port=${dport}`, `--user-data-dir=${join(SCRATCH, `profile-${dport}`)}`, "--no-first-run",
      "--no-default-browser-check", "--disable-extensions", `--window-size=${W},${H}`, "about:blank"],
    { stdio: "ignore" },
  );
  try {
    const base = `http://127.0.0.1:${port}`;
    await waitHttp(`${base}/api/settings`);
    const targets = await (await waitHttp(`http://127.0.0.1:${dport}/json/list`)).json();
    const cdp = await Cdp.open(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
    await cdp.send("Runtime.enable");
    await cdp.send("Page.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false });
    const run = (id) => cdp.eval(`(window.__app.run(${JSON.stringify(id)}), true)`);
    const dialog = async (name, cmd, wait = 500) => {
      await run(cmd);
      await cdp.until(`!!document.querySelector('[data-dialog="${name}"]')`, 8000, `${name} dialog`);
      await sleep(wait);
      return `[data-dialog="${name}"]`;
    };
    const project = slash(join(HOME, "projects", "Fjord", "Fjord.ymirland"));
    const initial = readFileSync(project);
    if (args.includes("--map") || args.includes("--city")) {
      const dir=join(ROOT,"out","visual");
      mkdirSync(dir,{recursive:true});
      await cdp.send("Page.addScriptToEvaluateOnNewDocument",{source:"localStorage.setItem("+JSON.stringify(SLUG+".prefs")+","+JSON.stringify(JSON.stringify({lang:"pt",lastProject:project,welcome:false}))+")"});
      await cdp.send("Page.navigate",{url:base+"/"});
      await cdp.until("window.__app?.doc.name==='Fjord' && !!document.querySelector('[data-ready]')");
      await cdp.click(".tools button");
      await cdp.until("!!document.querySelector('[data-extract]')");
      await cdp.eval("Array.from(document.querySelectorAll('.tools input[type=number]')).forEach((el,i)=>{Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,[-22.964,-43.197,-22.933,-43.163,12][i]);el.dispatchEvent(new Event('input',{bubbles:true}))})");
      await sleep(300);
      if(args.includes("--city"))await cdp.click("[data-vectors]");
      await cdp.click("[data-extract]");
      await cdp.until("!!document.querySelector('[data-use-area],.tools [role=alert]')",60000,"live tiles");
      const err=await cdp.eval("document.querySelector('.tools [role=alert]')?.innerText || ''");
      if(err)throw new Error(err);
      if(args.includes("--city")){
        await cdp.until("!!document.querySelector('[data-city-layer]')");
        console.log(await cdp.eval("document.querySelector('[data-city-count]').textContent"));
        await cdp.eval("document.querySelector('[data-city-toggle]').scrollIntoView({block:'center'})");
        await sleep(600);await cdp.shot(dir,"city");
        await cdp.click("[data-city-toggle]");
        await cdp.until("!document.querySelector('[data-city-layer]')");
        await cdp.click("[data-city-toggle]");
        await cdp.until("!!document.querySelector('[data-city-layer]')");
        cdp.close();return;
      }
      await sleep(600);await cdp.shot(dir,"map");
      const r=await cdp.eval("(()=>{const r=document.querySelector('.region').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()");
      if(r[2]<320)throw new Error("map too small");
      for(const [type,u,v] of [["mousePressed",.16,.14],["mouseMoved",.84,.85]]){
        await cdp.send("Input.dispatchMouseEvent",{type,x:r[0]+u*r[2],y:r[1]+v*r[3],buttons:1,button:"left",clickCount:1});
      }
      await cdp.until("!!document.querySelector('.yl-bounds')",3000,"selection bounds");
      await cdp.shot(dir,"selection");
      await cdp.send("Input.dispatchMouseEvent",{type:"mouseReleased",x:r[0]+.84*r[2],y:r[1]+.85*r[3],buttons:0,button:"left",clickCount:1});
      await cdp.until("!document.querySelector('.region')",3000,"crop selected");
      if(args.includes("--city"))await cdp.click("[data-vectors]");
      await cdp.click("[data-extract]");
      await cdp.until("!!document.querySelector('[data-use-area]')",30000,"cropped region");
      await cdp.click("[data-use-area]");
      await cdp.until("window.__app?.doc.graph.nodes[0].credits && !!document.querySelector('[data-ready]')",15000,"geo graph");
      await sleep(900);await cdp.shot(dir,"geograph");
      cdp.close();return;
    }
    if (args.includes("--interaction") || args.includes("--extensions") || args.includes("--erosion") || args.includes("--photo") || args.includes("--cliff") || args.includes("--library") || args.includes("--world") || args.includes("--lod") || args.includes("--materials") || args.includes("--lighting")) {
      const dir=join(ROOT,"out","visual");
      await cdp.send("Page.navigate",{url:base+"/"});
      await cdp.until("!!window.__app");
      await cdp.eval("localStorage.setItem("+JSON.stringify(SLUG+".prefs")+","+JSON.stringify(JSON.stringify({lang:"pt",lastProject:project,welcome:false}))+")");
      await cdp.send("Page.reload");
      await cdp.until("window.__app?.doc.name==='Fjord' && !!document.querySelector('[data-ready]')");
      await sleep(500);
      const ready=async()=>{await sleep(400);await cdp.until("!!document.querySelector('[data-ready]')",60000,"ready");await sleep(450);};
      const drag=async(from,to)=>{
        const [x,y]=await cdp.point(from);
        const [a,b]=await cdp.point(to);
        const mouse=(type,x,y,buttons)=>cdp.send("Input.dispatchMouseEvent",{type,x,y,buttons,button:"left",clickCount:1});
        await mouse("mouseMoved",x,y,0);
        await mouse("mousePressed",x,y,1);
        for(let i=1;i<=12;i++){await mouse("mouseMoved",x+(a-x)*i/12,y+(b-y)*i/12,1);await sleep(25);}
        await mouse("mouseReleased",a,b,0);await sleep(350);
      };
      // A small fixed graph for the checks that count nodes: the templates of the app may change.
      const fixedGraph=async()=>{
        writeFileSync(project,JSON.stringify({...JSON.parse(initial),graph:FIXED_GRAPH}));
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc.graph?.nodes.length===5 && !!document.querySelector('[data-ready]')",20000,"fixed graph");
        await ready();
      };
      if(args.includes("--lod")){
        await cdp.click("[data-preset=mountains]");await ready();
        const toggle=async()=>{
          await cdp.show("display");await cdp.click("[data-camera-lod]");await cdp.key("Escape");await sleep(600);
        };
        const capture=async()=>{
          await cdp.click("[data-photo]");
          await cdp.until("document.querySelector('[data-save-photo]')?.disabled===false",30000,"photo");
          const image=await cdp.eval("document.querySelector('.yl-proof canvas').toDataURL()");
          await cdp.click("[data-close-photo]");await sleep(400);
          return image;
        };
        const count=()=>cdp.eval("Number(document.querySelector('[data-lod-count]').dataset.triangles)");
        const reference=await capture();
        await toggle();
        const far=await count();
        await cdp.shot(dir,"lodFar");
        if(await capture()!==reference)throw Error("LOD changed full-resolution photo");
        if(await count()!==far)throw Error("LOD not restored after photo");
        const [x,y]=await cdp.point(".landscape > canvas");
        for(let i=0;i<9;i++){
          await cdp.send("Input.dispatchMouseEvent",{type:"mouseWheel",x,y,deltaX:0,deltaY:-210});
          await sleep(90);
        }
        await sleep(650);
        const near=await count();
        console.log({far,near});
        if(!(far>0&&near>far))throw Error("No distance refinement");
        await cdp.shot(dir,"lodNear");
        await toggle();await cdp.until("!document.querySelector('[data-lod-count]')");
        cdp.close();return;
      }
      if(args.includes("--materials")){
        await cdp.click("[data-preset=alluvial]");await ready();await sleep(900);
        await cdp.shot(dir,"alluvial");
        await cdp.click('[data-node="1"] header');await ready();
        await cdp.eval(`const wide=document.querySelector('input[type=range][aria-label="Erosão em escala ampla"]');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(wide,"85");wide.dispatchEvent(new Event("input",{bubbles:true}));true`);
        await ready();
        await cdp.eval("document.querySelector('[data-sync-hydro]').scrollIntoView({block:'center'})");
        await sleep(300);await cdp.click("[data-sync-hydro]");await ready();
        await cdp.until("window.__app.doc.graph.nodes.slice(1,4).every(n=>n.broad===85)");
        await cdp.shot(dir,"hydroSync");
        cdp.close();return;
      }
      if(args.includes("--lighting")){
        await cdp.click("[data-preset=mountains]");await ready();
        await cdp.show("display");
        await cdp.eval("const q=document.querySelector('[data-quality]');q.value='129';q.dispatchEvent(new Event('change',{bubbles:true}));true");
        await ready();
        await cdp.click("[data-lighting]");await ready();await sleep(800);
        await cdp.shot(dir,"lightMesh");
        await cdp.click("[data-lighting]");await ready();await sleep(800);
        await cdp.shot(dir,"lightGrid");
        cdp.close();return;
      }
      if(args.includes("--world")){
        await cdp.eval("document.querySelector('[data-op=ridges]').click()");
        await ready();
        await cdp.show("terrain");await cdp.click("[data-world]");
        await ready();
        for(const [key,text] of [["x","999999"],["z","-999999"],["width","2048"]]){
          const sel="[data-world-field="+key+"]";
          await cdp.eval("document.querySelector('"+sel+"').select()");
          await cdp.send("Input.insertText",{text});
          await cdp.eval("document.querySelector('"+sel+"').blur()");
          await cdp.until("window.__app.doc.graph.world."+key+"==="+text);
        }
        await cdp.eval("document.querySelector('[data-world-panel]').scrollIntoView({block:'center'})");
        await ready();await cdp.shot(dir,"world");
        await cdp.click("[data-step='→']");await ready();
        await cdp.until("window.__app.doc.graph.world.x===1000000");
        await cdp.shot(dir,"worldEast");
        await run("save");await cdp.until("!window.__app.dirty");
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc?.graph?.world?.x===1000000 && !!document.querySelector('[data-ready]')");
        cdp.close();return;
      }
      if(args.includes("--library")){
        const folder=join(ROOT,"out","libraries",String(Date.now()));
        mkdirSync(folder,{recursive:true});console.log(folder);
        await cdp.send("Browser.setDownloadBehavior",{behavior:"allow",downloadPath:folder});
        const click=async s=>{
          await cdp.eval("document.querySelector("+JSON.stringify(s)+").scrollIntoView({block:'center'})");
          await sleep(200);await cdp.click(s);
        };
        const stored="!!document.querySelector('[data-stored]')";
        await cdp.click("[data-preset=cliff]");await ready();
        await click("[data-presets]");
        await click("[data-preset-name]");
        await cdp.send("Input.insertText",{text:"Jotunheim"});
        await click("[data-store-preset]");await cdp.until(stored,5000,"store");
        await cdp.shot(dir,"library");
        await click("[data-export-presets]");
        const file=join(folder,"YmirLand.library.json");
        for(let i=0;i<50&&!existsSync(file);i++)await sleep(100);
        if(!existsSync(file))throw Error("collection download failed");
        await click("[data-remove-preset]");await click("[data-confirm-remove]");
        await cdp.until("!document.querySelector('[data-stored]')");
        await click("[data-preset=mountains]");await ready();
        const root=(await cdp.send("DOM.getDocument")).root;
        const input=await cdp.send("DOM.querySelector",{nodeId:root.nodeId,selector:"[data-library-file]"});
        await cdp.send("DOM.setFileInputFiles",{nodeId:input.nodeId,files:[file]});
        await cdp.until(stored,5000,"import");
        await click("[data-apply-preset]");await ready();
        await cdp.until("window.__app.doc.graph.nodes[2].overhang===16 && !!document.querySelector('[data-side-view]')");
        await cdp.click("[data-side-view]");await ready();
        await cdp.shot(dir,"libraryApplied");
        await run("undo");await ready();
        await cdp.until("window.__app.doc.graph.nodes.length===10");
        await run("save");await cdp.until("!window.__app.dirty");
        await cdp.send("Page.reload");await ready();
        await click("[data-presets]");await cdp.until(stored,5000,"reopen");
        cdp.close();return;
      }
      if(args.includes("--cliff")){
        await cdp.click("[data-preset=cliff]");await ready();
        await cdp.until("!!document.querySelector('[data-side-view]')");
        await cdp.shot(dir,"cliff");
        await cdp.click("[data-side-view]");await ready();
        await cdp.shot(dir,"cliffSide");
        await cdp.eval("document.querySelector('[data-displacement] input[type=range]').focus()");
        await cdp.send("Input.dispatchKeyEvent",{type:"keyDown",key:"ArrowRight",windowsVirtualKeyCode:39});
        await cdp.send("Input.dispatchKeyEvent",{type:"keyUp",key:"ArrowRight",windowsVirtualKeyCode:39});
        await cdp.until("window.__app.doc.graph.nodes[2].overhang===17");
        await ready();await run("save");await cdp.until("!window.__app.dirty");
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc?.graph?.nodes[2]?.overhang===17 && !!document.querySelector('[data-side-view]')");
        cdp.close();return;
      }
      if(args.includes("--photo")){
        await cdp.click("[data-preset=mountains]");await ready();
        const initial=await cdp.eval("document.querySelector('.landscape > canvas').width");
        const folder=join(ROOT,"out","photo",String(Date.now()));
        mkdirSync(folder,{recursive:true});console.log(folder);
        const debug=await Cdp.open((await (await waitHttp("http://127.0.0.1:"+dport+"/json/version")).json()).webSocketDebuggerUrl);
        const ids=(await debug.send("SystemInfo.getProcessInfo")).processInfo.map(p=>p.id).filter(id=>id>0);
        debug.close();
        const monitor=process.platform==="win32"?spawn("pwsh",["-NoProfile","-File",join(ROOT,"scripts","measure_photo.ps1"),ids.join(","),folder],{windowsHide:true,stdio:"inherit"}):null;
        try{
          if(monitor)for(let i=0;i<80&&!existsSync(join(folder,"rss.csv"));i++)await sleep(100);
          for(const [label,size] of [["first",2048],["medium",4096],["large",8192],["repeat",2048]]){
            const downloadPath=join(folder,label);mkdirSync(downloadPath);
            await cdp.send("Browser.setDownloadBehavior",{behavior:"allow",downloadPath});
            const start=Date.now();
            if(label==="first")await cdp.click("[data-photo]");
            else await cdp.click("[data-photo-size='"+size+"']");
            await cdp.until("!!document.querySelector(\"[data-rendered='"+size+"']\")",90000,"render "+size);
            const rendered=Date.now();
            if(size===8192){
              await cdp.shot(dir,"photo8k");
              await cdp.click("[data-zoom]");
              await cdp.until("document.querySelector('.yl-proof canvas').clientWidth===8192");
              await cdp.shot(dir,"photoDetail");
            }
            await cdp.click("[data-save-photo]");
            const file=join(downloadPath,"YmirLand-"+size+".png");
            for(let i=0;i<600&&!existsSync(file);i++)await sleep(100);
            if(!existsSync(file))throw Error("missing "+file);
            writeFileSync(join(downloadPath,"times.json"),JSON.stringify({start,rendered,end:Date.now()}));
            console.log(label,rendered-start,"ms");
          }
          await cdp.click("[data-close-photo]");
          await cdp.until("document.querySelector('.landscape > canvas').width==="+initial);
          await cdp.click("[data-photo]");
          await cdp.eval("document.querySelectorAll('[data-photo-size]')[2].click()");
          await cdp.until("document.querySelector('.yl-photo progress').max===64 && document.querySelector('.yl-photo progress').value>0");
          if(await cdp.eval("document.querySelector('.yl-photo progress').value===64"))throw Error("missed cancellation");
          await cdp.click("[data-close-photo]");
          await cdp.until("!document.querySelector('.yl-photo') && document.querySelector('.landscape > canvas').width==="+initial);
          writeFileSync(join(folder,"restored.json"),JSON.stringify({width:initial,cancelled:true}));
        }finally{writeFileSync(join(folder,"stop"),"");}
        cdp.close();return;
      }
      if(args.includes("--erosion")){
        await cdp.click("[data-preset=mountains]");
        await ready();
        await cdp.click('[data-node="0"] header');
        await cdp.eval("document.querySelector('[data-op=hydroYL]').click()");
        await ready();
        if(args.includes("--broad")){
          await cdp.eval(`const broad=document.querySelector('input[type=range][aria-label="Erosão em escala ampla"]');broad.scrollIntoView({block:"center"});Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,"value").set.call(broad,"85");broad.dispatchEvent(new Event("input",{bubbles:true}));true`);
          await ready();await cdp.until("window.__app.doc.graph.nodes.at(-1).broad===85");
          await cdp.shot(dir,"broad");cdp.close();return;
        }
        const action=async selector=>{
          await cdp.eval("document.querySelector('[data-pass]').scrollIntoView({block:'center'})");
          await sleep(250);await cdp.click(selector);
        };
        const saved=async count=>cdp.until("window.__app.doc.graph.nodes.at(-1).phases?.length==="+count,12000,"checkpoint "+count);
        await action("[data-checkpoint]");await saved(1);await ready();
        await cdp.shot(dir,"erosionSaved");
        await run("save");await cdp.until("!window.__app.dirty");
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc?.graph && document.querySelectorAll('[data-nodes] [data-node]').length===window.__app.doc.graph.nodes.length");
        await ready();
        await cdp.click('[data-node="'+(await cdp.eval("window.__app.doc.graph.nodes.length-1"))+'"] header'); // a reload selects the final output
        await cdp.until("!!document.querySelector('[data-resume]')");
        await saved(1);await ready();
        await action("[data-resume]");await ready();
        await cdp.shot(dir,"erosionResume");
        await action("[data-revert-pass]");await ready();
        await action("[data-resume]");await ready();
        await action("[data-checkpoint]");await saved(2);await ready();
        await action("[data-reset-pass]");
        await cdp.until("!window.__app.doc.graph.nodes.at(-1).phases");
        await ready();cdp.close();return;
      }
      if(args.includes("--extensions")){
        await fixedGraph();
        await cdp.click('[data-node="0"] header');
        await cdp.click("[data-extensions]");
        await cdp.click("[data-example]");
        await cdp.until("!!document.querySelector('[data-expand]')",5000,"load sample");
        await cdp.eval("document.querySelector('[data-expand]').scrollIntoView({block:'center'})");
        await cdp.click("[data-control=terraces]");
        await cdp.until("document.querySelector('[data-control=terraces]').value!=='9'");
        const terraces=await cdp.eval("Number(document.querySelector('[data-control=terraces]').value)");
        await cdp.click("[data-expand]");
        await cdp.until("window.__app.doc.graph.nodes[6]?.amount==="+terraces,6000,"expand with control");
        await ready();
        await cdp.shot(dir,"extension");
        await cdp.click("[data-enable]");
        await cdp.until("!document.querySelector('[data-expand]')");
        await run("save");await cdp.until("!window.__app.dirty");
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc?.graph?.nodes.length===9 && !!document.querySelector('[data-enable]')");
        await cdp.click("[data-extensions]");
        await cdp.until("!document.querySelector('[data-enable]').checked");
        await cdp.click("[data-unload]");
        await cdp.until("!document.querySelector('[data-enable]') && window.__app.doc.graph.nodes.length===9");
        const root=(await cdp.send("DOM.getDocument")).root;
        const file=await cdp.send("DOM.querySelector",{nodeId:root.nodeId,selector:"[data-extension-file]"});
        await cdp.send("DOM.setFileInputFiles",{nodeId:file.nodeId,files:[join(ROOT,"web/src/fjord.extension.json")]});
        await cdp.until("!!document.querySelector('[data-expand]')",6000,"install from disk");
        await cdp.click("[data-unload]");
        await cdp.send("Page.reload");
        await cdp.until("window.__app?.doc?.graph?.nodes.length===9 && !!document.querySelector('[data-ready]')");
        await ready();await cdp.shot(dir,"extensionRemoved");
        await cdp.click('[data-node="8"] header'); // the group to capture: a reload selects the final output
        await cdp.click("[data-extensions]");
        await cdp.click("[data-author]");
        await cdp.click("[data-author-name]");
        await cdp.send("Input.insertText",{text:"Nordlys"});
        await cdp.click("[data-capture]");
        await cdp.until("!!document.querySelector('[data-binding=input1]')",5000,"author extension");
        await cdp.eval("document.querySelector('[data-author]').scrollIntoView({block:'start'})");
        await sleep(350);await cdp.shot(dir,"extensionAuthor");
        await cdp.eval("document.querySelector('[data-expand]').scrollIntoView({block:'center'})");
        await cdp.click("[data-expand]");
        await cdp.until("window.__app.doc.graph.nodes.length===13",6000,"reapply captured group");
        await ready();
        cdp.close();return;
      }
      await cdp.click("[data-preset=mountains]");
      await ready();
      await cdp.shot(dir,"mountains");
      await fixedGraph();
      const handle=(i,k)=>'[data-node="'+i+'"] [data-handleid="'+k+'"]';
      await drag(handle(0,"h"),handle(4,"mask"));
      await cdp.until("window.__app.doc.graph.nodes[4].mask===2",2000,"type rejection");
      await drag(handle(0,"h"),handle(4,"a"));
      await cdp.until("window.__app.doc.graph.nodes[4].a===0",3000,"manual connection");
      await ready();
      await cdp.shot(dir,"rewire");
      await cdp.click('[data-node="1"] header');
      await cdp.until("window.__app.selected===1",4000,"selection");
      await cdp.click(".yl-props input[type=range]");
      await cdp.until("window.__app.doc.graph.nodes[1].amount!==7",3000,"slider");
      await ready();await cdp.shot(dir,"properties");
      await cdp.show("display");
      await cdp.eval("const q=document.querySelector('[data-quality]');q.value='513';q.dispatchEvent(new Event('change',{bubbles:true}));true");
      await ready();
      await cdp.until("JSON.parse(localStorage.getItem('ymirland.view')).samples===513 && !!document.querySelector('[data-ready]')",5000,"quality");
      await cdp.shot(dir,"quality");
      await cdp.key("Escape");await cdp.click("[data-stats]");await cdp.shot(dir,"stats");
      await cdp.click("[data-spin]");await sleep(800);await cdp.shot(dir,"turntable");await cdp.click("[data-spin]");
      await run("save");await cdp.until("!window.__app.dirty");
      await cdp.show("output");
      await cdp.eval("(()=>{const s=document.querySelector('[data-tolerance]');s.value='5';s.dispatchEvent(new Event('change',{bubbles:true}));s.scrollIntoView({block:'center'})})()");
      await sleep(300);
      await cdp.shot(dir,"adaptive");
      await cdp.eval("(()=>{const s=document.querySelector('select[data-engine]');s.value='both';s.dispatchEvent(new Event('change',{bubbles:true}));s.scrollIntoView({block:'center'})})()");
      await cdp.until("JSON.parse(localStorage.getItem('ymirland.view')).target==='both' && document.querySelector('select[data-engine]').value==='both'",5000,"dual export");
      await cdp.until("!!document.querySelector('.yl-estimate [data-memory=estimate]')",6000,"build estimate");
      await sleep(3400);await cdp.shot(dir,"engines");
      await cdp.eval("(()=>{const s=document.querySelector('select[data-tiles]');s.value='4';s.dispatchEvent(new Event('change',{bubbles:true}));s.scrollIntoView({block:'center'})})()");
      await cdp.until("document.querySelector('.yl-estimate').textContent.includes('129²')",6000,"4x4 terrain grid");
      await cdp.eval("document.querySelectorAll('.toast-close').forEach(button=>button.click())");
      await sleep(500);await cdp.shot(dir,"unityTiles");
      const tileResolution=async size=>{
        await cdp.eval("(()=>{const s=document.querySelector('[data-tile-resolution]');s.value='"+size+"';s.dispatchEvent(new Event('change',{bubbles:true}));s.scrollIntoView({block:'center'})})()");
        await sleep(500);
      };
      await tileResolution(1025);
      await cdp.until("document.querySelector('.yl-grid-summary')?.textContent.includes('4097')");
      await cdp.eval("document.querySelector('.yl-grid-summary input[type=number]').select()");
      await cdp.send("Input.insertText",{text:"42"});
      await cdp.until("JSON.parse(localStorage.getItem('ymirland.view')).detail===42");
      await cdp.shot(dir,"refinedTiles");
      await tileResolution(0);
      await run("export");await cdp.until("window.__app.log.some(l=>JSON.stringify(l).includes('.zip'))",120000,"export");
      await cdp.shot(dir,"export");
      await cdp.eval("document.querySelectorAll('.toast-close').forEach(button=>button.click())");
      await cdp.click("[data-stats]");
      await cdp.click("[data-preset=polar]");await ready();await sleep(1500);
      await cdp.until("window.__app.doc.graph.nodes[2]?.op==='polarYL'");
      await cdp.click('[data-node="3"] header');
      await ready();await sleep(650);
      await cdp.shot(dir,"polarPreset");
      await cdp.show("node");
      await cdp.click('[data-node="1"] header');
      await cdp.until("!!document.querySelector('[data-sync-polar]')");
      await cdp.eval("(()=>{const el=document.querySelector('.yl-slider input[aria-label^=Corrente]').parentElement.querySelector('input[type=number]');el.select()})()");
      await cdp.send("Input.insertText",{text:"155"});await sleep(400);
      await cdp.eval("document.querySelector('[data-sync-polar]').scrollIntoView({block:'center'})");
      await cdp.click("[data-sync-polar]");
      await cdp.until("window.__app.doc.graph.nodes[2].bearing===155",5000,"polar current sync");
      await cdp.click("[data-preset=islands]");await ready();await sleep(4100);await cdp.shot(dir,"islandsPreset");
      await cdp.click("[data-preset=polar]");await ready(); // four nodes: the checks below count them
      const typeText=async(selector,value)=>{
        await cdp.eval("(()=>{const el=document.querySelector("+JSON.stringify(selector)+");el.scrollIntoView({block:'center'});el.select()})()");
        await cdp.send("Input.insertText",{text:value});await sleep(450);
      };
      await cdp.click('[data-node="0"] header');
      await cdp.eval("document.querySelector('.yl-params').open=true");
      await typeText("[data-vars]","base = roughness / 2");
      await typeText("[data-formula]","base + 5");
      await cdp.eval("(()=>{const s=document.querySelector('[data-override]');s.value='129';s.dispatchEvent(new Event('change',{bubbles:true}));s.scrollIntoView({block:'center'})})()");
      await ready();
      await cdp.until("window.__app.doc.graph.nodes[0].resolution===129 && window.__app.doc.graph.nodes[0].expression==='base + 5'",4000,"mixed resolution");
      await cdp.shot(dir,"parameters");
      await run("save");
      await cdp.until("!window.__app.dirty",6000,"parameter save");
      const savedGraph=JSON.parse(readFileSync(project,"utf8")).graph;
      if(savedGraph.variables!=="base = roughness / 2" || savedGraph.nodes[0].resolution!==129 ||
          savedGraph.nodes[0].expression!=="base + 5") throw new Error("graph parameters not saved");
      await cdp.send("Page.reload");
      await cdp.until("window.__app?.doc.graph?.nodes[0].expression==='base + 5' && !!document.querySelector('[data-ready]')",15000,"graph parameters restored");
      await sleep(500);
      await cdp.click('[data-node="3"] header');
      await typeText(".yl-props input[type=text], .yl-props > input","Ymir Coast");
      await typeText(".yl-search input","Ymir Coast");
      await cdp.until("!!document.querySelector('[data-match]')",4000,"named node found");
      await cdp.shot(dir,"search");
      await cdp.click("[data-notes]");
      await cdp.click("[data-item=i1]");
      await typeText("[data-field-input=notes]","# Ymir Coast\n- **Qualidade** 513 × 513\n- Lago a 12%\n- <b>Copernicus</b>");
      await cdp.until("!!document.querySelector('[data-note-preview] strong') && !document.querySelector('[data-note-preview] b')",4000,"markdown preview");
      await cdp.eval("document.querySelector('[data-note-preview]').scrollIntoView({block:'center'})");
      await cdp.shot(dir,"notes");
      await cdp.click('[data-node="0"] header');
      await cdp.until("!!document.querySelector('.yl-props')",4000,"inspector restored");
      await run("save");await cdp.until("!window.__app.dirty");
      await cdp.click("[data-library]");
      const addBlock=async name=>{
        const selector="[data-op="+name+"]";
        await cdp.eval("document.querySelector("+JSON.stringify(selector)+").scrollIntoView({block:'center'})");
        await cdp.click(selector);await ready();
      };
      await addBlock("portalYL");
      await typeText("[data-group-path]","Fjord/Serra");
      await cdp.click("[data-receiver]");
      await ready();
      await typeText("[data-group-path]","Fjord/Litoral");
      await cdp.click("[data-jump]");
      await typeText(".yl-props > input","Fjord Base");
      await cdp.eval("document.querySelectorAll('[data-member]')[1].scrollIntoView({block:'center'})");
      await cdp.click('[data-member="5"]');
      await cdp.until("document.querySelector('[data-jump]')?.innerText.includes('Fjord Base')",4000,"renamed portal");
      await cdp.shot(dir,"groups");
      await addBlock("stackYL");
      await cdp.click('[data-layer="0"] button:nth-of-type(2)');
      await ready();
      await cdp.until("window.__app.doc.graph.nodes[6].layers[0].op==='smoothYL'",4000,"stack order");
      await run("save");await cdp.until("!window.__app.dirty");
      await cdp.send("Page.reload");
      await cdp.until("window.__app?.doc.graph?.nodes[6]?.layers[0].op==='smoothYL' && window.__app.doc.graph.nodes[5].a===4 && !!document.querySelector('[data-ready]') && !!document.querySelector('[data-member]')",15000,"nested group restored");
      await sleep(600);await cdp.shot(dir,"reorder");
      await cdp.click("[data-history]");
      await cdp.until("!!document.querySelector('[data-revision]')",5000,"saved revisions");
      await cdp.click("[data-revision]");
      await cdp.until("!!document.querySelector('[data-restore]')",5000,"version preview");
      await cdp.shot(dir,"versions");
      await cdp.click("[data-restore]");
      await cdp.until("window.__app.dirty && window.__app.doc.graph.nodes.length===4",4000,"restore into editor");
      if(JSON.parse(readFileSync(project,"utf8")).graph.nodes.length!==7)throw new Error("restore changed disk");
      await run("undo");
      await cdp.until("window.__app.doc.graph.nodes.length===7",4000,"undo restore");
      await cdp.click("[data-history]");
      await cdp.click("[data-reports]");
      await cdp.until("!!document.querySelector('[data-build=ok]')",5000,"export diagnostics");
      await cdp.until("!!document.querySelector('[data-build=ok] [data-memory=measured]')",5000,"peak RSS");
      await cdp.shot(dir,"reports");
      for(let i=1;i<=3;i++){
        await cdp.click("[data-enqueue]");
        await cdp.until("document.querySelectorAll('[data-job]').length==="+i+" && !document.querySelector('[data-enqueue]').disabled",8000,"enqueue "+i);
      }
      await cdp.shot(dir,"queue");
      await cdp.click("[data-job]:nth-of-type(2) [data-cancel-job]");
      await cdp.until("document.querySelectorAll('[data-job]').length===2",5000,"cancel middle");
      await cdp.click("[data-run-jobs]");
      await cdp.until("!document.querySelector('[data-job]') && document.querySelectorAll('[data-build=ok]').length===3",45000,"run remaining builds");
      await cdp.until("document.querySelectorAll('[data-build=ok] [data-memory=measured]').length===3",5000,"queue RSS");
      await cdp.shot(dir,"finished");
      cdp.close();return;
    }
    if (gallery) {
      const dir=join(ROOT,"out","visual");
      const graphs=JSON.parse(readFileSync(join(dir,"fixtures.json"),"utf8"));
      const galleryLang=opt("--lang","pt")==="en"?"en":"pt";
      const outputDir=join(dir,galleryLang==="en"?"en":".");
      mkdirSync(outputDir,{recursive:true});
      await cdp.send("Page.navigate",{url:base+"/"});
      await cdp.until("!!window.__app");
      await cdp.eval("localStorage.setItem("+JSON.stringify(SLUG+".prefs")+","+JSON.stringify(JSON.stringify({lang:galleryLang,lastProject:project,welcome:false}))+")");
      for (const [name,graph] of Object.entries(graphs)) {
        if (ONLY && !ONLY.has(name)) continue;
        writeFileSync(project,JSON.stringify({...JSON.parse(initial),graph}));
        await cdp.send("Page.navigate",{url:base+"/?case="+name});
        await cdp.until("location.search==="+JSON.stringify("?case="+name)+" && window.__app?.doc.graph?.nodes.at(-1).op==="+JSON.stringify(name)+" && !!document.querySelector('[data-ready]')",30000,name);
        await cdp.eval("document.querySelector('[data-op="+name+"]').scrollIntoView({block:'center'})");
        await sleep(500);
        await cdp.shot(outputDir,name);
      }
      cdp.close();
      return;
    }
    for (const lang of LANGS) {
      const dir = join(ROOT, "docs", "site", "public", "images", lang === "pt" ? "ui-pt" : "ui");
      for (const [name, take] of Object.entries(SHOTS)) {
        if (ONLY && !ONLY.has(name)) continue;
        // a fresh page per picture: no menu, dialog or toast left over from the previous one
        const query="?doc="+lang+"-"+name;
        const {identifier}=await cdp.send("Page.addScriptToEvaluateOnNewDocument",{
          source:"localStorage.setItem("+JSON.stringify(SLUG+".prefs")+","+JSON.stringify(JSON.stringify({lang,lastProject:project,welcome:false}))+")"
        });
        await cdp.send("Page.navigate", {url:base+"/"+query});
        await cdp.until("location.search==="+JSON.stringify(query)+" && window.__app?.doc.name==='Fjord' && !!document.querySelector('[data-ready]')",60000,"open "+query);
        await cdp.send("Page.removeScriptToEvaluateOnNewDocument",{identifier});
        if (name === "context-menu") {
          await cdp.click("[data-notes]");
          await cdp.click('[data-item="i1"]');
        }
        await sleep(400);
        const clip = await take(cdp, run, dialog);
        await cdp.until("!!document.querySelector('[data-ready], [data-map-area]')", 60000, "terrain generated");
        await new Promise(resolve => setTimeout(resolve, 350));
        await cdp.shot(dir, name, clip);
        if (name === "real-map") {
          await run("areaTerrain"); // the app remembers the work area
          await sleep(1000);
        }
        if (name === "nodes") {
          await run("save");
          await cdp.until("!window.__app.dirty", 6000, "graph saved");
          if (JSON.parse(readFileSync(project, "utf8")).graph.nodes[3].b !== 0) throw new Error("graph not saved");
          await cdp.send("Page.reload");
          await cdp.until("window.__app?.doc.graph?.nodes[3]?.b === 0 && !!document.querySelector('[data-ready]')", 60000, "graph reopened");
          writeFileSync(project, initial);
        }
      }
    }
    cdp.close();
  } finally {
    server.kill();
    // Edge hands the window to another process, so killing the one we started leaves the profile open: ask the
    // browser itself to close through its debugging port, then kill what is left.
    try {
      const { webSocketDebuggerUrl } = await (await fetch(`http://127.0.0.1:${dport}/json/version`)).json();
      const b = await Cdp.open(webSocketDebuggerUrl);
      await Promise.race([b.send("Browser.close"), sleep(3000)]).catch(() => {});
      b.close();
    } catch {}
    if (process.platform === "win32") spawnSync("taskkill", ["/pid", String(chrome.pid), "/T", "/F"], { stdio: "ignore" });
    else chrome.kill();
  }
}

main().catch((e) => {
  console.error(e.message ?? e);
  process.exit(1);
});





