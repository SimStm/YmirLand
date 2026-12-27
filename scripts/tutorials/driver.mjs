// Drives the real app in Edge or Chrome through the DevTools protocol, for the tutorial videos: a scratch app folder,
// a page server of its own, a pointer drawn on the page (the pointer of the computer is never moved) and helpers
// that act like a person: move, click, drag, type.
import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import http from "node:http";
import net from "node:net";

export const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const PY = process.platform === "win32" ? join(ROOT, ".venv/Scripts/python.exe") : join(ROOT, ".venv/bin/python");
const BROWSERS = [
  process.env.FORGE_BROWSER,
  "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Microsoft/Edge/Application/msedge.exe",
  "C:/Program Files/Google/Chrome/Application/chrome.exe",
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
].filter(Boolean);
const slash = (p) => p.replace(/\\/g, "/");
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const freePort = () =>
  new Promise((res) => {
    const s = net.createServer().listen(0, "127.0.0.1", () => {
      const p = s.address().port;
      s.close(() => res(p));
    });
  });

async function waitHttp(url, ms = 30000) {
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

// The pointer of the video: follows the mouse events of the page and rings on a press.
const POINTER = `(() => {
  const start = () => {
    if (document.getElementById("tutorial-pointer")) return;
    const el = document.createElement("div");
    el.id = "tutorial-pointer";
    el.style.cssText = "position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;transform:translate(960px,560px)";
    el.innerHTML = '<svg width="30" height="36" viewBox="0 0 30 36" style="filter:drop-shadow(0 2px 3px #000a)"><path d="M2 2 L2 27 L8.6 21.2 L13 31.5 L17.6 29.5 L13.2 19.5 L22 19 Z" fill="#fff" stroke="#14181d" stroke-width="2" stroke-linejoin="round"/></svg>';
    document.documentElement.append(el);
    const at = (e) => { el.style.transform = "translate(" + e.clientX + "px," + e.clientY + "px)"; };
    for (const type of ["pointermove", "mousemove", "dragover"]) addEventListener(type, at, true);
    addEventListener("pointerdown", (e) => {
      const ring = document.createElement("div");
      ring.style.cssText = "position:fixed;z-index:2147483646;pointer-events:none;border:3px solid #ffb347;border-radius:50%;width:12px;height:12px;left:" + (e.clientX - 9) + "px;top:" + (e.clientY - 9) + "px";
      document.documentElement.append(ring);
      ring.animate([{ transform: "scale(1)", opacity: 1 }, { transform: "scale(3.4)", opacity: 0 }], { duration: 450 }).onfinish = () => ring.remove();
    }, true);
  };
  document.readyState === "loading" ? addEventListener("DOMContentLoaded", start) : start();
})()`;

export class App {
  /** @param o lang "en" | "pt"; window: a visible window for OBS (default: headless); project: a name to create;
   * zoom: size of the interface; network of the server is on only when a tutorial imports a map. */
  static async open(o) {
    const a = new App();
    try {
      return await a.start(o);
    } catch (e) {
      a.browser?.kill();
      a.server?.kill();
      throw e;
    }
  }
  async start(o) {
    const a = this;
    Object.assign(a, { lang: "en", window: false, width: 1920, height: 1080, project: "Fjord", ...o });
    a.scratch = join(ROOT, ".cache", "tutorial-" + a.lang + "-" + process.pid);
    a.home = join(a.scratch, "home");
    mkdirSync(join(a.scratch, "pointer"), { recursive: true });
    writeFileSync(join(a.scratch, "pointer", "location.json"), JSON.stringify({ home: slash(a.home) }));
    a.env = { ...process.env, YMIRLAND_CONFIG_DIR: join(a.scratch, "pointer"), FORGE_APPS_DIR: join(a.scratch, "registry") };
    delete a.env.YMIRLAND_HOME;
    for (const p of ["MAPTILER", "OPENTOPOGRAPHY", "OPENROUTER"]) delete a.env["YMIRLAND_KEY_" + p];
    Object.assign(a.env, a.environment);
    a.cli("new-project", a.project, ...(a.sample ? ["--sample", a.sample] : []));
    const port = await freePort();
    a.dport = await freePort();
    a.server = spawn(PY, [...(a.server ? [a.server] : ["-m", "ymirland"]), "serve", "--port", String(port)], { cwd: ROOT, env: a.env, stdio: "ignore", windowsHide: true });
    a.base = `http://127.0.0.1:${port}`;
    const flags = [`--remote-debugging-port=${a.dport}`, `--user-data-dir=${join(a.scratch, "profile")}`, "--no-first-run",
      "--no-default-browser-check", "--disable-extensions", "--disable-features=CalculateNativeWinOcclusion,Translate",
      "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", `--force-device-scale-factor=${a.scale ?? 1}`];
    if (a.window) flags.push(`--app=${a.base}/favicon.ico`, `--window-position=${a.at ?? "3500,120"}`, `--window-size=${a.width + 16},${a.height + 40}`);
    else flags.push("--headless=new", `--window-size=${a.width},${a.height}`, "about:blank");
    a.browser = spawn((a.window ? [...BROWSERS].reverse() : BROWSERS).find((b) => existsSync(b)), flags, { stdio: "ignore" });
    await waitHttp(`${a.base}/api/settings`);
    let page;
    for (let i = 0; i < 100 && !page; i++) {
      page = (await (await waitHttp(`http://127.0.0.1:${a.dport}/json/list`)).json()).find((t) => t.type === "page");
      if (!page) await sleep(150);
    }
    a.ws = new WebSocket(page.webSocketDebuggerUrl);
    a.pending = new Map();
    a.id = 0;
    await new Promise((res, rej) => { a.ws.addEventListener("open", res, { once: true }); a.ws.addEventListener("error", rej, { once: true }); });
    a.ws.addEventListener("message", (ev) => {
      const m = JSON.parse(ev.data);
      if (m.method === "Page.javascriptDialogOpening") a.send("Page.handleJavaScriptDialog", { accept: true }).catch(() => {});
      const p = a.pending.get(m.id);
      if (p) { a.pending.delete(m.id); m.error ? p.reject(new Error(m.error.message)) : p.resolve(m.result); }
    });
    a.x = 960; a.y = 560;
    await a.send("Runtime.enable");
    await a.send("Page.enable");
    if (!a.window) await a.send("Emulation.setDeviceMetricsOverride", { width: a.width, height: a.height, deviceScaleFactor: 1, mobile: false });
    await a.send("Page.addScriptToEvaluateOnNewDocument", { source: `addEventListener("DOMContentLoaded",()=>{const go=()=>${a.swapping()};new MutationObserver(go).observe(document.body,{childList:true,subtree:true,characterData:true});})` });
    if (a.pointer !== false) await a.send("Page.addScriptToEvaluateOnNewDocument", { source: POINTER });
    await a.send("Browser.setDownloadBehavior", { behavior: "allow", downloadPath: join(a.scratch, "downloads") });
    a.file = slash(join(a.home, "projects", a.project, a.project + ".ymirland"));
    const prefs = { lang: a.lang, lastProject: a.file, welcome: false, ...(a.prefs ?? {}) };
    await a.send("Page.addScriptToEvaluateOnNewDocument", { source: `localStorage.setItem("ymirland.prefs", localStorage.getItem("ymirland.prefs") ?? ${JSON.stringify(JSON.stringify(prefs))});` + (a.view ? `localStorage.setItem("ymirland.view", localStorage.getItem("ymirland.view") ?? ${JSON.stringify(JSON.stringify(a.view))});` : "") });
    await a.send("Page.navigate", { url: a.base + "/" });
    await a.until(`window.__app?.doc.name===${JSON.stringify(a.project)}`, 30000);
    await a.ready();
    if (a.window) await a.fitWindow();
    return a;
  }
  /** Sizes the window until the page is exactly width x height; the frame around it is cut by edit.py. */
  async fitWindow() {
    const { windowId } = await this.send("Browser.getWindowForTarget");
    for (let i = 0; i < 4; i++) {
      const [iw, ih, ow, oh] = await this.eval("[innerWidth,innerHeight,outerWidth,outerHeight]");
      this.outer = [ow, oh, iw, ih];
      if (iw === this.width && ih === this.height) break;
      await this.send("Browser.setWindowBounds", { windowId, bounds: { width: ow + this.width - iw, height: oh + this.height - ih } });
      await sleep(500);
    }
    this.frame = [this.outer[0], this.outer[1] + (this.outer[1] % 2)];
    this.crop = [(this.outer[0] - this.width) >> 1, this.outer[1] - this.height];
    this.windowTitle = await this.eval("document.title");
  }
  cli(...args) {
    const r = spawnSync(PY, ["-m", "ymirland", ...args], { cwd: ROOT, env: this.env, encoding: "utf8", windowsHide: true });
    if (r.status !== 0) throw new Error(args.join(" ") + "\n" + r.stderr);
    return r.stdout;
  }
  send(method, params = {}) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params }));
    return new Promise((resolve, reject) => this.pending.set(id, { resolve, reject }));
  }
  async eval(expression) {
    const r = await this.send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  }
  async until(expression, ms = 60000) {
    const end = Date.now() + ms;
    while (Date.now() < end) {
      const v = await this.eval(expression).catch(() => undefined);
      if (v) return v;
      await sleep(100);
    }
    throw new Error("timeout: " + expression);
  }
  /** Waits until the terrain of the last edit is on the screen. */
  async ready(ms = 90000) {
    await sleep(350);
    await this.until("!!document.querySelector('[data-ready]') && !document.querySelector('[data-working]')", ms);
    await sleep(250);
  }
  /** Moves the pointer along a slightly curved line. */
  async move(x, y, ms = 420) {
    const { x: x0, y: y0 } = this;
    const far = Math.hypot(x - x0, y - y0);
    const n = Math.max(6, Math.round(Math.min(ms, 120 + far * 0.7) / 16));
    const bend = Math.min(60, far * 0.08);
    for (let i = 1; i <= n; i++) {
      const t = i / n, k = t * t * (3 - 2 * t), b = Math.sin(Math.PI * k) * bend;
      await this.mouse("mouseMoved", x0 + (x - x0) * k + (far ? ((y - y0) / far) * b : 0), y0 + (y - y0) * k - (far ? ((x - x0) / far) * b : 0), this.held ? 1 : 0);
      await sleep(8);
    }
    this.x = x; this.y = y;
  }
  mouse(type, x, y, buttons = 0, button = "left", extra = {}) {
    return this.send("Input.dispatchMouseEvent", { type, x, y, buttons, button: buttons || type !== "mouseMoved" ? button : "none", clickCount: type === "mouseMoved" ? 0 : 1, ...extra });
  }
  async point(selector, scroll = true) {
    const p = await this.eval(`(() => { const el = [...document.querySelectorAll(${JSON.stringify(selector)})].find((e) => e.getBoundingClientRect().width); if (!el) return null;
      const s = el.getBoundingClientRect(); if (${scroll} && !el.closest(".react-flow")) { let p = el.parentElement; let hidden = s.top < 40 || s.bottom > innerHeight - 30;
        while (p && !hidden) { const q = p.getBoundingClientRect(); if (getComputedStyle(p).overflowY !== "visible" && (s.top < q.top || s.bottom > q.bottom)) hidden = true; p = p.parentElement; }
        if (hidden) el.scrollIntoView({ block: "center", behavior: "instant" }); }
      const r = el.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, r.width, r.height, r.x, r.y]; })()`);
    if (!p) throw new Error("no element " + selector);
    return p;
  }
  async click(selector, o = {}) {
    await this.point(selector);
    await sleep(60);
    const p = await this.point(selector);
    const [x, y] = [p[0] + (o.dx ?? 0), p[1] + (o.dy ?? 0)];
    await this.move(x, y);
    await sleep(90);
    const button = o.button ?? "left", b = button === "right" ? 2 : 1;
    await this.mouse("mousePressed", x, y, b, button);
    await sleep(60);
    await this.mouse("mouseReleased", x, y, 0, button);
    await sleep(o.wait ?? 220);
  }
  async drag(x0, y0, x1, y1, ms = 900, button = "left") {
    await this.move(x0, y0);
    const b = button === "right" ? 2 : 1;
    await this.mouse("mousePressed", x0, y0, b, button);
    const n = Math.round(ms / 24);
    for (let i = 1; i <= n; i++) {
      const t = i / n, k = t * t * (3 - 2 * t);
      await this.mouse("mouseMoved", x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, b, button);
      await sleep(14);
    }
    await this.mouse("mouseReleased", x1, y1, 0, button);
    this.x = x1; this.y = y1;
    await sleep(150);
  }
  async type(text, each = 55) {
    for (const c of text) { await this.send("Input.insertText", { text: c }); await sleep(each); }
  }
  async key(key, o = {}) {
    const vk = { Escape: 27, Enter: 13, Tab: 9, Delete: 46, ArrowRight: 39, ArrowLeft: 37, ArrowUp: 38, ArrowDown: 40 }[key] ?? key.toUpperCase().charCodeAt(0);
    const p = { key, code: o.code ?? (key.length === 1 ? "Key" + key.toUpperCase() : key), windowsVirtualKeyCode: vk, modifiers: (o.ctrl ? 2 : 0) | (o.shift ? 8 : 0) };
    await this.send("Input.dispatchKeyEvent", { type: key === "Enter" || (key.length === 1 && !o.ctrl) ? "keyDown" : "rawKeyDown", ...p, ...(key === "Enter" ? { text: "\r" } : {}) });
    await this.send("Input.dispatchKeyEvent", { type: "keyUp", ...p });
    await sleep(o.wait ?? 200);
  }
  /** The rectangle around every element of the selectors, grown by `pad`. */
  async rect(selectors, pad = 12) {
    const r = await this.eval(`(() => { let b = null;
      for (const s of ${JSON.stringify([selectors].flat())}) for (const el of document.querySelectorAll(s)) { const q = el.getBoundingClientRect(); if (!q.width) continue;
        b = b ? [Math.min(b[0], q.left), Math.min(b[1], q.top), Math.max(b[2], q.right), Math.max(b[3], q.bottom)] : [q.left, q.top, q.right, q.bottom]; }
      return b; })()`);
    if (!r) throw new Error("no element " + selectors);
    const x = Math.max(0, r[0] - pad), y = Math.max(0, r[1] - pad);
    return { x, y, width: Math.min(this.width - x, r[2] - r[0] + 2 * pad), height: Math.min(this.height - y, r[3] - r[1] + 2 * pad) };
  }
  async wheel(x, y, deltaY, times = 1, each = 60) {
    await this.move(x, y);
    for (let i = 0; i < times; i++) { await this.send("Input.dispatchMouseEvent", { type: "mouseWheel", x, y, deltaX: 0, deltaY }); await sleep(each); }
  }
  /** Serves one file to the page, for the films of the Unity tutorial. */
  async serve(file) {
    this.files ??= new Map();
    if (!this.fileServer) {
      this.fileServer = http.createServer((q, r) => {
        const path = this.files.get(q.url);
        if (!path) return void r.writeHead(404).end();
        r.writeHead(200, { "Content-Type": "video/mp4" }).end(readFileSync(path));
      });
      await new Promise((ok) => this.fileServer.listen(0, "127.0.0.1", ok));
    }
    const name = "/" + this.files.size + ".mp4";
    this.files.set(name, file);
    return `http://127.0.0.1:${this.fileServer.address().port}${name}`;
  }
  /** Replaces this computer's paths by neutral ones before a picture. */
  neutral() {
    return this.eval(this.swapping());
  }
  swapping() {
    return `(() => { const home=${JSON.stringify(slash(this.home))}, user=${JSON.stringify(slash(homedir()))};
      const swap=(v)=>v.split(home).join("C:/Users/you/Documents/YmirLand").split(user).join("C:/Users/you").split(user.replaceAll("/","\\\\")).join("C:\\\\Users\\\\you");
      const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);for(let n=w.nextNode();n;n=w.nextNode()){const v=swap(n.nodeValue);if(v!==n.nodeValue)n.nodeValue=v;}
      for(const el of document.querySelectorAll("input"))if(swap(el.value)!==el.value)el.value=swap(el.value); })()`;
  }
  async shot(file, clip) {
    await this.neutral();
    const webp = file.endsWith(".webp");
    const r = await this.send("Page.captureScreenshot", { format: webp ? "webp" : "png", ...(webp ? { quality: 90 } : {}), ...(clip ? { clip: { ...clip, scale: 1 } } : {}) });
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(file, Buffer.from(r.data, "base64"));
  }
  async close() {
    try { await Promise.race([this.send("Browser.close"), sleep(3000)]); } catch {}
    this.ws.close();
    this.server.kill();
    this.fileServer?.close();
    await sleep(1500);
    rmSync(this.scratch, { recursive: true, force: true, maxRetries: 20, retryDelay: 500 });
  }
}
