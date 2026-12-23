// The verbs of a tutorial video: every step has a caption in both languages and acts on the real app through App.
// A log of the steps (caption, times of acting and of waiting) goes beside the recording; edit.py turns it into the
// timelapse and the subtitles.
import { sleep } from "./driver.mjs";
import { t as word } from "../../web/src/i18n.ts";

const PORTS = ["a", "b", "c", "mask"];
const CARD = (title, sub, foot) => `<div id="tutorial-card" style="position:fixed;inset:0;z-index:2147483645;display:grid;place-content:center;gap:18px;text-align:center;color:#eef4fa;background:radial-gradient(circle at 50% 35%,#17324a,#0b1119 70%);font-family:Segoe UI,system-ui,sans-serif;transition:opacity .45s">
  <img src="/brand/app-icon.svg" style="width:120px;height:120px;margin:0 auto"><div style="font-size:30px;color:#8fc7ec;font-weight:600">YmirLand</div>
  <div style="font-size:68px;font-weight:700;line-height:1.1;max-width:1500px">${title}</div><div style="font-size:32px;color:#b9c8d6;max-width:1300px;margin:0 auto">${sub}</div><div style="font-size:22px;color:#7f93a6">${foot ?? ""}</div></div>`;

export class Kit {
  constructor(app) {
    this.app = app;
    this.lang = app.lang;
    this.log = [];
    this.w = (key) => word(this.lang, key);
  }
  mark(kind) {
    this.log.push({ at: Date.now() - this.zero, kind });
  }
  step(caption) {
    this.log.push({ at: Date.now() - this.zero, kind: "step", ...caption });
  }
  /** Waits for the terrain; the editor of the video runs this part much faster. */
  async ready() {
    this.mark("wait");
    await this.app.ready();
    this.mark("act");
  }
  async hold(ms) {
    this.mark("hold");
    await sleep(ms);
    this.mark("act");
  }
  async card(title, sub, foot) {
    await this.app.eval(`(document.getElementById("tutorial-card")?.remove(), document.body.insertAdjacentHTML("beforeend", ${JSON.stringify(CARD(title, sub, foot))}), true)`);
  }
  async uncard() {
    await this.app.eval(`(()=>{const c=document.getElementById("tutorial-card");if(!c)return;c.style.opacity=0;setTimeout(()=>c.remove(),460)})()`);
    await sleep(520);
  }
  /** A film over the whole window, for what happens in another program. */
  async film(file) {
    const url = await this.app.serve(file);
    this.mark("wait");
    await this.app.eval(`new Promise((ok,no)=>{const old=document.getElementById("tutorial-film"),v=document.createElement("video");v.muted=true;v.src=${JSON.stringify(url)};v.style.cssText="position:fixed;inset:0;width:100%;height:100%;z-index:2147483644;background:#000";
      v.onerror=()=>no(new Error("film "+v.src));v.oncanplaythrough=()=>{v.oncanplaythrough=null;v.id="tutorial-film";document.getElementById("tutorial-pointer")?.style.setProperty("display","none");document.body.append(v);v.play().then(()=>{old?.remove();ok(true)},no)}})`);
    this.mark("hold");
    await this.app.until(`document.getElementById("tutorial-film").ended`, 60000);
    this.mark("act");
  }
  graph(expression = "") {
    return this.app.eval("window.__app.doc.graph" + expression);
  }
  /** Shows a press on a control whose own popup (a list, a colour) belongs to the system and would not be recorded,
   * then gives it the value. */
  async pick(selector, value) {
    const a = this.app;
    await a.point(selector);
    await sleep(60);
    const [x, y] = await a.point(selector);
    await a.move(x, y);
    await a.eval(`window.dispatchEvent(new PointerEvent("pointerdown",{clientX:${x},clientY:${y}}))`);
    await sleep(260);
    await this.value(selector, value);
    await sleep(240);
  }
  value(selector, value) {
    return this.app.eval(`(()=>{const el=[...document.querySelectorAll(${JSON.stringify(selector)})].find(e=>e.getBoundingClientRect().width);
      const proto=el.tagName==="SELECT"?HTMLSelectElement:HTMLInputElement;Object.getOwnPropertyDescriptor(proto.prototype,"value").set.call(el,${JSON.stringify(String(value))});
      el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}));return true})()`);
  }
  async slide(label, value) {
    const a = this.app, sel = `input[type=range][aria-label=${JSON.stringify(label)}]`;
    await a.point(sel);
    await sleep(60);
    const [, , w, , left] = await a.point(sel), y = (await a.point(sel))[1];
    const [min, max, now] = await a.eval(`(()=>{const e=[...document.querySelectorAll(${JSON.stringify(sel)})].find(e=>e.getBoundingClientRect().width);return [+e.min,+e.max,+e.value]})()`);
    const at = (v) => left + 8 + ((v - min) / (max - min)) * (w - 16);
    if (Math.abs(at(now) - at(value)) > 3) await a.drag(at(now), y, at(value), y, 420);
    await this.value(sel, value);
    await sleep(160);
  }
  async tab(name) {
    const sel = `[data-seg="props"] [data-value="${name}"]`;
    if ((await this.app.eval(`document.querySelector(${JSON.stringify(sel)})?.getAttribute("aria-checked")`)) !== "true") await this.app.click(sel);
  }
  async terrain({ relief, seed }) {
    await this.tab("terrain");
    if (relief !== undefined) await this.slide(this.w("heightScale"), relief);
    if (seed !== undefined) await this.pick(`.yl-slider:has(input[aria-label=${JSON.stringify(this.w("seed"))}]) input[type=number]`, seed);
    await this.ready();
  }
  /** Adds a node with the quick insert and brings its links and settings to what the tutorial needs. */
  async add(op, o = {}) {
    const a = this.app, count = await this.graph(".nodes.length");
    await a.click("[data-quick-add]");
    await a.until("!!document.querySelector('[data-quick] input')", 5000);
    await a.type(this.w(op) + (o.amount === undefined ? "" : " " + o.amount), 34);
    await a.until(`!!document.querySelector('[data-quick-op="${op}"]')`, 8000);
    await sleep(180);
    if (await a.eval(`document.querySelector('[data-quick] [aria-selected=true]')?.dataset.quickOp===${JSON.stringify(op)}`)) await a.key("Enter");
    else await a.click(`[data-quick-op="${op}"]`);
    await a.until("window.__app.doc.graph.nodes.length===" + (count + 1), 8000);
    await sleep(250);
    await this.links(count, o);
    if (o.set || o.colors) await this.settings(o.set ?? {}, o.colors);
    await this.ready();
    return count;
  }
  async links(i, o) {
    await this.tab("node");
    for (const k of PORTS) {
      if (o[k] === undefined) continue;
      if ((await this.graph(`.nodes[${i}].${k}`)) !== o[k]) await this.pick(`[data-port=${k}]`, o[k]);
      const now = await this.graph(`.nodes[${i}].${k}`);
      if (now !== o[k]) throw new Error(`node ${i} port ${k}: ${now}, wanted ${o[k]}`);
    }
  }
  async settings(set, colors) {
    const a = this.app;
    for (const [name, value] of Object.entries(set)) {
      if (name === "ramp") {
        await a.click("[data-ramp-open]");
        await a.until(`!!document.querySelector('[data-ramp="${value}"]')`, 8000);
        await a.click(`[data-ramp="${value}"]`);
        await a.click("[data-ramp-open]", { wait: 80 });
      } else if (typeof value === "string") await this.pick(`[data-set=${name}]`, value);
      else await this.slide(this.w("set_" + name), value);
    }
    if (colors) for (const [i, c] of colors.entries()) {
      const at = `(()=>{const e=document.querySelectorAll("input[type=color]")[${i}];e.dataset.tutorial=${i};return true})()`;
      await a.eval(at);
      await this.pick(`[data-tutorial="${i}"]`, c);
    }
  }
  async select(i) {
    await this.app.click(`[data-node="${i}"] header`);
    await this.app.until("window.__app.doc.graph && window.__app.selected==="+i, 5000).catch(() => {});
  }
  /** Reads one of the maps a simulation leaves: its button in Properties. */
  async tap(i, map) {
    const count = await this.graph(".nodes.length");
    await this.select(i);
    await this.tab("node");
    await this.app.click(`[data-tap=${map}]`);
    await this.app.until("window.__app.doc.graph.nodes.length===" + (count + 1), 8000);
    await this.ready();
    return count;
  }
  async quality(samples) {
    await this.app.click('[data-open="display"]');
    await this.pick("[data-quality]", samples);
    await this.ready();
    await this.app.key("Escape");
  }
  /** The 3D view over the whole window, turning. */
  async show(ms = 5200) {
    await this.app.click('.dock-group:has([data-mode="3d"]) [data-dock="maximize"]');
    await this.ready();
    await this.app.click("[data-spin]");
    await this.app.move(1500, 960);
    await this.hold(ms);
    await this.app.click("[data-spin]");
  }
}
