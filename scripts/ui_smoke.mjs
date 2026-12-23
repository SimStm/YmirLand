#!/usr/bin/env node
// UI smoke test of the shell: drives the system Edge or Chrome headless through the DevTools protocol (Node's built-in
// WebSocket, no npm package). Every menu opens, the command palette, Preferences, Shortcuts, About and Feedback open and
// close, theme and language switch, a new editor panel opens, a tab dragged onto a panel's edge makes a new split, the side panel's Library / History / Notes tabs switch,
// the explorer's context menus open (empty area and an item), and the page logs no error.
//
//   node scripts/ui_smoke.mjs [--screenshot FILE] [--keep]
//
// Needs web/dist (npm run build in web/) and .venv (or YMIRLAND_PYTHON). Runs in a throwaway app folder (--home out/ui-smoke/home) with the
// feedback URL pointed at a local stand-in, so nothing leaves this computer. Prints one JSON line; exit code 0 when
// every check passes. Model: AskrGarden's scripts/ui_smoke.mjs.
import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import net from "node:net";
import http from "node:http";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const shotPath = args.includes("--screenshot") ? args[args.indexOf("--screenshot") + 1] : null;
const VENV = process.platform === "win32" ? join(ROOT, ".venv", "Scripts", "python.exe") : join(ROOT, ".venv", "bin", "python");
const PY = process.env.YMIRLAND_PYTHON || (existsSync(VENV) ? VENV : "python"); // pytest passes its own interpreter
const OUT = join(ROOT, "out", "ui-smoke");
const BROWSERS = [
  process.env.YMIRLAND_BROWSER,
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/microsoft-edge",
].filter(Boolean);

const checks = [];
const check = (name, ok, detail) => {
  checks.push({ name, ok: !!ok, ...(detail === undefined ? {} : { detail }) });
  if (!ok) throw new Error(`check failed: ${name} ${detail === undefined ? "" : JSON.stringify(detail)}`);
};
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
      // "leave site?" (unsaved changes) would block a navigation for ever in a headless browser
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
  /** Centre of the first element matching `selector` (scrolled into view), or an error. */
  async point(selector, dy = null) {
    const pt = await this.eval(`(() => {
      const el = document.querySelector(${JSON.stringify(selector)});
      if (!el) return null;
      // React Flow undoes any scroll of its own container, so a node is never scrolled: its rectangle would be stale.
      if (!el.closest(".react-flow")) el.scrollIntoView({block: "center", inline: "center"});
      const r = el.getBoundingClientRect();
      return [r.x + r.width / 2, r.y + ${dy === null ? "Math.min(r.height / 2, 10)" : dy}];
    })()`);
    if (!pt) throw new Error(`no element ${selector}`);
    return pt;
  }
  /** A real mouse click (pressed and released) on the first element matching `selector`. */
  async click(selector, opts = {}) {
    const pt = await this.point(selector);
    await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: pt[0], y: pt[1] });
    for (const type of ["mousePressed", "mouseReleased"]) {
      await this.send("Input.dispatchMouseEvent", { type, x: pt[0], y: pt[1], button: opts.button ?? "left", clickCount: opts.count ?? 1 });
    }
  }
  /** A real drag with the mouse from one point to another, in small steps (dnd-kit needs to see the movement). */
  async drag(from, to, modifiers = 0) {
    const steps = 14;
    const shift = { key: "Shift", code: "ShiftLeft", windowsVirtualKeyCode: 16 };
    if (modifiers & 8) await this.send("Input.dispatchKeyEvent", { type: "rawKeyDown", ...shift, modifiers: 8 }); // React Flow watches the key
    await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: from[0], y: from[1], modifiers });
    await this.send("Input.dispatchMouseEvent", { type: "mousePressed", x: from[0], y: from[1], button: "left", clickCount: 1, modifiers });
    for (let i = 1; i <= steps; i++) {
      const x = from[0] + ((to[0] - from[0]) * i) / steps;
      const y = from[1] + ((to[1] - from[1]) * i) / steps;
      await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x, y, button: "left", buttons: 1, modifiers });
      await sleep(25);
    }
    await sleep(120);
    await this.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: to[0], y: to[1], button: "left", clickCount: 1, modifiers });
    if (modifiers & 8) await this.send("Input.dispatchKeyEvent", { type: "keyUp", ...shift });
    await sleep(200);
  }
  /** A key press; `mods`: 1 alt, 2 ctrl, 4 meta, 8 shift. */
  async key(key, mods = 0, code = undefined) {
    const vk = key.length === 1 ? key.toUpperCase().charCodeAt(0) : { Enter: 13, Escape: 27, F1: 112, Delete: 46 }[key];
    const base = { key, code: code ?? (key.length === 1 ? "Key" + key.toUpperCase() : key), windowsVirtualKeyCode: vk, modifiers: mods };
    await this.send("Input.dispatchKeyEvent", { type: "rawKeyDown", ...base });
    await this.send("Input.dispatchKeyEvent", { type: "keyUp", ...base });
    await sleep(120);
  }
  /** Set the value of an input or select the way a user edit does (React sees it). */
  async setValue(selector, value, enter = false) {
    const ok = await this.eval(`(() => {
      const el = document.querySelector(${JSON.stringify(selector)});
      if (!el) return false;
      const proto = el instanceof HTMLSelectElement ? HTMLSelectElement.prototype : el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      Object.getOwnPropertyDescriptor(proto, "value").set.call(el, ${JSON.stringify(String(value))});
      el.dispatchEvent(new Event(el instanceof HTMLSelectElement ? "change" : "input", {bubbles: true}));
      ${enter ? 'el.dispatchEvent(new KeyboardEvent("keydown", {key: "Enter", bubbles: true}));' : ""}
      return true;
    })()`);
    if (!ok) throw new Error(`no element ${selector}`);
  }
  async shot(file, clip) {
    const shot = await this.send("Page.captureScreenshot", { format: "png", ...(clip ? { clip: { ...clip, scale: 1 } } : {}) });
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, Buffer.from(shot.data, "base64"));
  }
  close() {
    this.ws.close();
  }
  /** Waits until `expr` is truthy. Return plain values: a DOM node cannot be returned by value (use `!!`). */
  async until(expr, ms = 30000, what = expr) {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      const v = await this.eval(expr).catch(() => undefined);
      if (v) return v;
      await sleep(100);
    }
    throw new Error(`timeout: ${what}`);
  }
}

const app = `(window.__app ?? {})`;
const dialogOpen = (name) => `!!document.querySelector('[data-dialog="${name}"]')`;
const anyDialog = `!!document.querySelector('[data-dialog]')`;

async function main() {
  if (!existsSync(join(ROOT, "web", "dist", "index.html"))) throw new Error("web/dist missing: run npm run build in web/");
  const browser = BROWSERS.find((b) => existsSync(b));
  if (!browser) throw new Error("no Edge or Chrome found (set YMIRLAND_BROWSER)");
  rmSync(OUT, { recursive: true, force: true });
  mkdirSync(join(OUT, "home"), { recursive: true });

  // A stand-in for the author's feedback API (ymirland/feedback.py, YMIRLAND_FEEDBACK_URL): nothing leaves this computer.
  const fakeApi = http.createServer((rq, rs) => {
    rq.resume();
    rq.on("end", () => {
      rs.writeHead(201, { "Content-Type": "application/json" });
      rs.end(JSON.stringify({ _id: "smoke" }));
    });
  });
  await new Promise((ok) => fakeApi.listen(0, "127.0.0.1", ok));

  const port = await freePort();
  const server = spawn(PY, ["-m", "ymirland", "--home", join(OUT, "home"), "serve", "--port", String(port)], {
    cwd: ROOT,
    stdio: ["ignore", "pipe", "pipe"],
    env: { ...process.env, YMIRLAND_NO_NATIVE_PICK: "1", YMIRLAND_FEEDBACK_URL: `http://127.0.0.1:${fakeApi.address().port}/feedbacks` },
  });
  let serverLog = "";
  server.stdout.on("data", (d) => (serverLog += d));
  server.stderr.on("data", (d) => (serverLog += d));

  const dport = await freePort();
  const profile = join(ROOT, ".cache", `ui-smoke-profile-${dport}`);
  const chrome = spawn(
    browser,
    ["--headless=new", `--remote-debugging-port=${dport}`, `--user-data-dir=${profile}`, "--no-first-run",
     "--no-default-browser-check", "--disable-extensions", "--window-size=1600,950", "--use-angle=swiftshader",
     "--enable-unsafe-swiftshader", ...(process.env.CI ? ["--no-sandbox"] : []), "about:blank"],
    { stdio: "ignore" },
  );

  const t0 = Date.now();
  const pageErrors = [];
  try {
    const base = `http://127.0.0.1:${port}`;
    await waitHttp(`${base}/api/settings`);
    const targets = await (await waitHttp(`http://127.0.0.1:${dport}/json/list`)).json();
    const cdp = await Cdp.open(targets.find((t) => t.type === "page").webSocketDebuggerUrl);
    cdp.ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.method === "Runtime.exceptionThrown") pageErrors.push(msg.params.exceptionDetails?.exception?.description ?? "exception");
      if (msg.method === "Runtime.consoleAPICalled" && msg.params.type === "error")
        pageErrors.push(msg.params.args.map((a) => a.value ?? a.description ?? "").join(" "));
    });
    await cdp.send("Runtime.enable");
    await cdp.send("Page.enable");
    await cdp.send("Page.navigate", { url: `${base}/` });
    await cdp.until(`!!${app}.server`, 30000, "page talks to the server");
    check("page ready", true);

    // The first run opens the welcome window; Escape closes it and the menu brings it back.
    await cdp.until(dialogOpen("welcome"), 10000, "welcome window");
    check("welcome window with templates", (await cdp.eval(`document.querySelectorAll('[data-dialog="welcome"] [data-template]').length`)) >= 5);
    await cdp.key("Escape", 0, "Escape");
    await cdp.until(`!${anyDialog}`, 5000, "welcome closes");

    // Every menu of the menu bar opens and shows items.
    const menus = await cdp.eval(`[...document.querySelectorAll("[data-menu]")].map(m => m.dataset.menu)`);
    check("menus", menus.length >= 4, menus);
    for (const id of menus) {
      await cdp.click(`[data-menu="${id}"]`);
      const items = await cdp.until(`document.querySelectorAll('[role="menu"] [role="menuitem"]').length`, 5000, `menu ${id}`);
      check(`menu ${id} opens`, items > 0, items);
      await cdp.key("Escape", 0, "Escape");
      await cdp.until(`!document.querySelector('[role="menu"]')`, 5000, `menu ${id} closes`);
    }

    // Dialogs through their commands: open, then close with Escape.
    for (const [cmd, name] of [["palette", "palette"], ["prefs", "prefs"], ["shortcuts", "shortcuts"], ["about", "about"], ["feedback", "feedback"]]) {
      await cdp.eval(`${app}.run(${JSON.stringify(cmd)})`);
      await cdp.until(`!!document.querySelector('[data-dialog]')`, 5000, `${cmd} opens`);
      const opened = await cdp.eval(`document.querySelector('[data-dialog]').dataset.dialog`);
      check(`${cmd} dialog`, !!opened, opened);
      await cdp.key("Escape", 0, "Escape");
      await cdp.until(`!document.querySelector('[data-dialog]')`, 5000, `${cmd} closes`);
    }
    // Preferences ▸ App folder shows the download cache (geography_cache): a size, a limit and Clear.
    await cdp.eval(`${app}.run("prefs")`);
    const card = await cdp.until(`document.querySelector('[data-pref="gpu-name"]')?.textContent`, 20000, "graphics card in Preferences");
    check("graphics card in Preferences", card.length > 3, card);
    await cdp.click('[data-dialog="prefs"] [data-tab-id="files"]');
    const cache = await cdp.until(`(document.querySelector('[data-pref="cache-size"]')?.textContent ?? "").includes("MB") &&
      document.querySelector('[data-pref="cache-size"]').textContent`, 5000, "download cache size");
    check("download cache in Preferences", /\/ 2048 MB/.test(cache), cache);
    // Link a folder (Forge apps): no native dialog here (YMIRLAND_NO_NATIVE_PICK), so the page asks for the path as
    // text. (Change folder is disabled: --home fixes the app folder for this run.)
    check("app folder fixed by --home", await cdp.eval(`document.querySelector('[data-pref="home-change"]').disabled`));
    await cdp.click('[data-dialog="prefs"] [data-tab-id="apps"]');
    await cdp.click('[data-pref="app-link"]');
    await cdp.until(`!!document.querySelector('[data-ask="cancel"]')`, 5000, "folder prompt fallback");
    check("folder picker falls back to a prompt", true);
    await cdp.click('[data-ask="cancel"]');
    await cdp.until(`!document.querySelector('[data-ask="cancel"]')`, 5000, "prompt closes");
    await cdp.key("Escape", 0, "Escape");
    await cdp.until(`!${anyDialog}`, 5000, "prefs closes");
    // The palette also opens from its toolbar button and from Ctrl+K.
    await cdp.click('[data-tb="palette"]');
    await cdp.until(dialogOpen("palette"), 5000, "palette from the toolbar");
    await cdp.key("Escape", 0, "Escape");
    await cdp.until(`!${anyDialog}`, 5000, "palette closes");
    await cdp.key("k", 2);
    await cdp.until(dialogOpen("palette"), 5000, "palette from Ctrl+K");
    await cdp.key("Escape", 0, "Escape");
    await cdp.until(`!${anyDialog}`, 5000, "palette closes");
    check("palette from toolbar and Ctrl+K", true);

    // Theme and language switch from the toolbar.
    const theme = await cdp.eval(`document.documentElement.dataset.theme`);
    await cdp.click('[data-tb="theme"]');
    await cdp.until(`document.documentElement.dataset.theme !== ${JSON.stringify(theme)}`, 5000, "theme switch");
    check("theme switches", true, theme);
    const lang = await cdp.eval(`${app}.prefs.lang`);
    const label = await cdp.eval(`document.querySelector('[data-menu="file"]').textContent`);
    await cdp.click('[data-tb="lang"]');
    await cdp.until(`${app}.prefs.lang !== ${JSON.stringify(lang)}`, 5000, "language switch");
    await cdp.until(`document.querySelector('[data-menu="file"]').textContent !== ${JSON.stringify(label)}`, 5000, "menu relabelled");
    check("language switches", true, lang);
    await cdp.click('[data-tb="lang"]');
    await cdp.click('[data-tb="theme"]');

    // A context menu on the workspace, and a second editor panel.
    const before = await cdp.eval(`${app}.panels.length`);
    await cdp.eval(`${app}.run("newEditor")`);
    await cdp.until(`${app}.panels.length > ${before}`, 5000, "new editor");
    check("new editor panel", true, before);
    // Context menus: on the empty part of the explorer and on an item (created first if the document has none).
    const rightClick = async (pt) => {
      for (const type of ["mousePressed", "mouseReleased"])
        await cdp.send("Input.dispatchMouseEvent", { type, x: pt[0], y: pt[1], button: "right", clickCount: 1 });
    };
    const contextMenu = async (name, pt) => {
      await rightClick(pt);
      const items = await cdp.until(`document.querySelector('[data-context="${name}"]')?.querySelectorAll('[role="menuitem"]').length`, 5000,
        `context menu ${name} at ${pt} on ` + await cdp.eval(`document.elementFromPoint(${pt[0]}, ${pt[1]})?.className`));
      check(`context menu ${name}`, items > 0, items);
      await cdp.key("Escape", 0, "Escape");
      await cdp.until(`!document.querySelector('[data-context]')`, 5000, `context menu ${name} closes`);
    };
    // Drag the log's tab (it shares a group with the graph) onto the right part of the first view: it gets its own group.
    const groupRect = (panel) => cdp.eval(`(() => { const b = document.querySelector('[data-tab="${panel}"]');
      const r = b?.closest("[data-group]")?.getBoundingClientRect(); return r && [r.x, r.y, r.width, r.height]; })()`);
    const ed = await groupRect("editor:1");
    const logBefore = await groupRect("log");
    check("log and editor groups", ed && logBefore, { ed, logBefore });
    await cdp.drag(await cdp.point('[data-tab="log"]'), [ed[0] + ed[2] * 0.9, ed[1] + ed[3] * 0.55]);
    const logAfter = await cdp.until(`(() => { const b = document.querySelector('[data-tab="log"]');
      const r = b?.closest("[data-group]")?.getBoundingClientRect(); return r && r.x > ${ed[0] + ed[2] * 0.4} && [r.x, r.y, r.width, r.height]; })()`,
      5000, "log docked to the right of the editor");
    const edAfter = await groupRect("editor:1");
    check("tab drag to a new split", Math.abs(logAfter[1] - edAfter[1]) < 40 && logAfter[0] >= edAfter[0] + edAfter[2] - 8,
      { logBefore, logAfter, edAfter });

    // A template: the final output is selected; picking another node moves the view, not the output.
    const graph = (what) => cdp.eval(`${app}.${what}`);
    await cdp.eval(`${app}.run("layout:default")`);
    await cdp.click('[data-preset="mountains"]');
    await cdp.until(`document.querySelectorAll("[data-nodes] [data-node]").length > 8`, 10000, "template nodes");
    await cdp.until(`!!document.querySelector('[data-editor="editor:1"] canvas')`, 60000, "3D view");
    const final = await cdp.eval(`+document.querySelector('[data-node][data-final]').dataset.node`);
    // The graph is fitted to its panel as the nodes get their pictures: a click counts once it stands still.
    // Frames count, not time: without a graphics card one can take a second.
    const where = () => cdp.eval(`(async () => { for (let i = 0; i < 3; i++) await new Promise(requestAnimationFrame); const r = document.querySelector('[data-node="3"]').getBoundingClientRect(); return [r.x, r.y, r.width].join(); })()`);
    for (let last = "", still = 0, tries = 0; still < 2 && tries < 100; tries++) {
      const now = await where();
      still = now === last ? still + 1 : 0;
      last = now;
    }
    await cdp.click('[data-node="3"] header');
    await cdp.until(`document.querySelector('[data-editor="editor:1"]').dataset.nodeShown === "3"`, 5000, "the view follows the selection");
    check("selection and final output are apart", (await cdp.eval(`+document.querySelector('[data-node][data-final]').dataset.node`)) === final && (await graph("selected")) === 3, final);
    // The maps of the simulation: a button adds a node that reads one.
    await cdp.click('[data-tap="wear"]');
    await cdp.until(`document.querySelectorAll("[data-nodes] [data-node]").length === ${final + 2}`, 5000, "map node");
    check("a simulation map becomes a node", true);
    // Pin the final output in the first view.
    await cdp.setValue('[data-editor="editor:1"] [data-view-node]', "final");
    await cdp.until(`document.querySelector('[data-editor="editor:1"]').dataset.nodeShown === "${final}"`, 5000, "pinned view");
    await cdp.setValue('[data-editor="editor:1"] [data-view-node]', "");
    check("a view can stay on the final output", true);
    // Quick insert by keyboard, with an amount.
    await cdp.click("[data-quick-add]");
    await cdp.setValue("[data-quick] input", "terra 9");
    await cdp.until(`document.querySelectorAll("[data-quick-op]").length > 0`, 5000, "quick matches");
    await cdp.key("Enter", 0, "Enter");
    await cdp.until(`document.querySelectorAll("[data-nodes] [data-node]").length === ${final + 3}`, 5000, "quick insert");
    check("quick insert", true);
    // The Display card, and the layout with the graph in front.
    await cdp.click('[data-editor="editor:1"] [data-open="display"]');
    await cdp.until(`!!document.querySelector("[data-display]")`, 5000, "display card");
    await cdp.key("Escape", 0, "Escape");
    await cdp.eval(`${app}.run("layout:graph")`);
    await cdp.until(`!!document.querySelector(".yl-float [data-editor]")`, 5000, "floating view");
    check("graph layout with a floating view", true);
    await cdp.eval(`${app}.run("layout:default")`);
    // The real map, with its pictures blocked: this check uses no network.
    await cdp.send("Network.enable");
    await cdp.send("Network.setBlockedURLs", { urls: ["*/api/map*"] });
    await cdp.eval(`${app}.run("areaMap")`);
    await cdp.until(`!!document.querySelector("[data-map-area] [data-extract]")`, 5000, "map area");
    check("map area", (await cdp.until(`document.querySelectorAll("[data-map-area] [data-imagery] option").length`, 5000, "image sources")) > 1);
    await cdp.eval(`${app}.run("areaTerrain")`);
    await cdp.until(`!!document.querySelector('[data-editor="editor:1"]')`, 5000, "back to the terrain");

    // The side panel: Library (default), History, then Notes, which holds the explorer.
    for (const tab of ["history", "library", "notes"]) {
      await cdp.click(`[data-${tab}]`);
      await cdp.until(`document.querySelector("[data-${tab}]").getAttribute("aria-pressed") === "true"`, 5000, `side tab ${tab}`);
    }
    await cdp.until(`!!document.querySelector(".explorer-list")`, 5000, "explorer list");
    check("side tabs library, history, notes", true);
    // a point of the list itself (not an item), inside the viewport
    const pane = await cdp.eval(`(() => { const list = document.querySelector(".explorer-list"), r = list.getBoundingClientRect();
      const x = r.x + r.width/2;
      for (let y = Math.min(r.bottom, innerHeight) - 2; y > r.top; y -= 4)
        if (document.elementFromPoint(x, y) === list) return [x, y];
      return null; })()`);
    check("empty explorer area", !!pane);
    await contextMenu("explorer-pane", pane);
    if (!(await cdp.eval(`!!document.querySelector("[data-item]")`))) {
      await cdp.eval(`${app}.run("newItem")`);
      await cdp.until(`!!document.querySelector("[data-item]")`, 5000, "new item");
    }
    await contextMenu("item", await cdp.point("[data-item]"));

    if (shotPath) {
      await sleep(500);
      await cdp.shot(resolve(ROOT, shotPath));
      checks.push({ name: "screenshot", ok: true, detail: shotPath });
    }
    await sleep(300);
    check("no page errors", pageErrors.length === 0, pageErrors.slice(0, 5));
    console.log(JSON.stringify({ ok: true, seconds: (Date.now() - t0) / 1000, browser, checks }));
    cdp.close();
  } catch (e) {
    console.log(JSON.stringify({ ok: false, error: String(e.message ?? e), checks, pageErrors: pageErrors.slice(0, 5), server: serverLog.slice(-2000) }));
    process.exitCode = 1;
  } finally {
    try {
      const version = await (await fetch(`http://127.0.0.1:${dport}/json/version`)).json();
      const b = await Cdp.open(version.webSocketDebuggerUrl);
      await Promise.race([b.send("Browser.close").catch(() => {}), sleep(2000)]);
      b.close();
    } catch {}
    fakeApi.close();
    for (const child of [chrome, server]) {
      if (process.platform === "win32" && child.pid) spawnSync("taskkill", ["/PID", String(child.pid), "/T", "/F"]);
      else child.kill();
    }
    await sleep(500);
    try {
      rmSync(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 });
    } catch {}
    if (!args.includes("--keep")) rmSync(OUT, { recursive: true, force: true });
  }
}

main().finally(() => setTimeout(() => process.exit(), 300));
