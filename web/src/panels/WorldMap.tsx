// The world map the area is chosen on: Sentinel-2 tiles through the local server (GET /api/map), a square box that is
// moved and resized with the mouse, touch or the arrow keys.
import { Minus, Plus, Crosshair, RotateCw } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { mapTile } from "../api";
import { t } from "../i18n";
import { MAX_LAT, latAt, lonAt, sideMetres, sizeOf, worldX, worldY, type Bounds } from "../mercator";
import type { Lang } from "../types";

interface Eye {
  x: number;
  y: number;
  /** pixels per world width = 256 * 2^zoom; fractional while zooming with the wheel */
  zoom: number;
}
interface Tile {
  z: number;
  x: number;
  y: number;
}
const TOP = worldY(MAX_LAT);
const name = ({ z, x, y }: Tile) => `${z}/${x}/${y}`;
const UNDER = 60; // tiles of other zooms kept below the ones that are coming
export const MAP_CREDIT = "Sentinel-2 cloudless 2016 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2016)";

export function WorldMap({ box, onBox, lang, focus }: { box: Bounds; onBox: (b: Bounds) => void; lang: Lang; /** changes when the map should frame the box */ focus: number }) {
  const host = useRef<HTMLDivElement>(null);
  const [size, setSize] = useState({ w: 0, h: 0 });
  const [eye, setEye] = useState<Eye>({ x: 0.5, y: 0.5, zoom: 2 });
  const drag = useRef<{ kind: "map" | "move" | "nw" | "ne" | "sw" | "se"; x: number; y: number; eye: Eye; box: Bounds } | null>(null);
  const px = 256 * 2 ** eye.zoom;
  // What came and what did not, by tile. "tries" makes the address of a failed tile new, so the browser asks once more.
  const known = useRef(new Map<string, Tile & { came: boolean }>());
  const [, redraw] = useState(0);
  const tries = useRef(new Map<string, number>());
  const settle = (tile: Tile, came: boolean) => {
    known.current.delete(name(tile));
    known.current.set(name(tile), { ...tile, came });
    if (known.current.size > 600) known.current.delete(known.current.keys().next().value!);
    redraw((n) => n + 1);
  };
  const live = useRef({ eye, size });
  live.current = { eye, size };

  useEffect(() => {
    const watch = new ResizeObserver(() => host.current && setSize({ w: host.current.clientWidth, h: host.current.clientHeight }));
    watch.observe(host.current!);
    return () => watch.disconnect();
  }, []);
  const frame = () => {
    const { w, h } = { w: host.current!.clientWidth, h: host.current!.clientHeight };
    const side = worldX(box.east) - worldX(box.west);
    const zoom = Math.max(1, Math.min(17, Math.log2((0.5 * Math.min(w, h)) / 256 / side)));
    setEye({ x: (worldX(box.east) + worldX(box.west)) / 2, y: (worldY(box.north) + worldY(box.south)) / 2, zoom });
  };
  useEffect(frame, [focus]);
  const zoomBy = (step: number, at?: { x: number; y: number }) =>
    setEye((e) => {
      const { w, h } = live.current.size;
      const zoom = Math.max(1, Math.min(17, e.zoom + step));
      const a = at ?? { x: w / 2, y: h / 2 };
      const before = 256 * 2 ** e.zoom;
      const after = 256 * 2 ** zoom;
      // the point under the pointer stays
      return { zoom, x: clampX(e.x + (a.x - w / 2) * (1 / before - 1 / after)), y: clampY(e.y + (a.y - h / 2) * (1 / before - 1 / after)) };
    });
  useEffect(() => {
    const el = host.current!;
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      const r = el.getBoundingClientRect();
      zoomBy(-Math.sign(e.deltaY) * Math.min(1, Math.abs(e.deltaY) / 240), { x: e.clientX - r.left, y: e.clientY - r.top });
    };
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, []);

  const left = (x: number) => (x - eye.x) * px + size.w / 2;
  const top = (y: number) => (y - eye.y) * px + size.h / 2;
  const z = Math.max(0, Math.min(17, Math.round(eye.zoom)));
  const n = 2 ** z;
  const tiles: Tile[] = [];
  if (size.w) {
    const x0 = Math.max(0, Math.floor((eye.x - size.w / 2 / px) * n));
    const x1 = Math.min(n - 1, Math.floor((eye.x + size.w / 2 / px) * n));
    const y0 = Math.max(0, Math.floor((eye.y - size.h / 2 / px) * n));
    const y1 = Math.min(n - 1, Math.floor((eye.y + size.h / 2 / px) * n));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) tiles.push({ z, x, y });
  }
  const failed = tiles.filter((tile) => known.current.get(name(tile))?.came === false).length;
  const came = tiles.filter((tile) => known.current.get(name(tile))?.came).length;
  const coming = tiles.length - failed - came;
  // While tiles are coming, or did not come, the ones of the last zooms stay below them: the map is never empty.
  const under = coming || failed
    ? [...known.current.values()]
        .filter((k) => {
          const side = px / 2 ** k.z;
          const [a, b] = [(k.x / 2 ** k.z - eye.x) * px + size.w / 2, (k.y / 2 ** k.z - eye.y) * px + size.h / 2];
          return k.came && k.z !== z && Math.abs(k.z - z) <= 5 && a < size.w && b < size.h && a + side > 0 && b + side > 0;
        })
        .sort((a, b) => Math.abs(a.z - z) - Math.abs(b.z - z))
        .slice(0, UNDER)
        .reverse()
    : [];
  // Tiles that are in the cache come at once: say something only when it takes longer.
  const [slow, setSlow] = useState(false);
  useEffect(() => {
    if (!coming) return setSlow(false);
    const timer = setTimeout(() => setSlow(true), 300);
    return () => clearTimeout(timer);
  }, [coming > 0]);
  const retry = () => {
    for (const key of tiles.map(name))
      if (known.current.get(key)?.came === false) {
        known.current.delete(key);
        tries.current.set(key, (tries.current.get(key) ?? 0) + 1);
      }
    redraw((n) => n + 1);
  };

  const put = (x: number, y: number, side: number) => {
    const s = Math.max(1e-6, Math.min(0.2, side));
    const cx = Math.max(0, Math.min(1 - s, x));
    const cy = Math.max(TOP, Math.min(1 - TOP - s, y));
    onBox({ west: lonAt(cx), east: lonAt(cx + s), north: latAt(cy), south: latAt(cy + s) });
  };
  const start = (kind: NonNullable<typeof drag.current>["kind"]) => (e: React.PointerEvent) => {
    if (e.button) return;
    e.stopPropagation();
    host.current!.setPointerCapture(e.pointerId);
    drag.current = { kind, x: e.clientX, y: e.clientY, eye, box };
  };
  const move = (e: React.PointerEvent) => {
    const d = drag.current;
    if (!d) return;
    const dx = (e.clientX - d.x) / px;
    const dy = (e.clientY - d.y) / px;
    if (d.kind === "map") return setEye({ ...d.eye, x: clampX(d.eye.x - dx), y: clampY(d.eye.y - dy) });
    const w = worldX(d.box.west);
    const b = worldY(d.box.north);
    const side = worldX(d.box.east) - w;
    if (d.kind === "move") return put(w + dx, b + dy, side);
    // a corner: the opposite one stays, and the box stays square
    const east = d.kind.endsWith("e");
    const south = d.kind.startsWith("s");
    const next = Math.max(8 / px, side + ((east ? dx : -dx) + (south ? dy : -dy)) / 2);
    put(east ? w : w + side - next, south ? b : b + side - next, next);
  };
  const west = left(worldX(box.west));
  const north = top(worldY(box.north));
  const width = left(worldX(box.east)) - west;
  const measure = sizeOf(sideMetres(box), lang);
  const step = (e: React.KeyboardEvent) => {
    const by = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
    const side = worldX(box.east) - worldX(box.west);
    if (by) put(worldX(box.west) + (by[0] * side) / 10, worldY(box.north) + (by[1] * side) / 10, side);
    else if (e.key === "+" || e.key === "=" || e.key === "-") {
      const next = side * (e.key === "-" ? 1 / 1.1 : 1.1);
      put(worldX(box.west) - (next - side) / 2, worldY(box.north) - (next - side) / 2, next);
    } else return;
    e.preventDefault();
    e.stopPropagation();
  };
  return (
    <div className="yl-world-map" ref={host} data-world-map onPointerDown={start("map")} onPointerMove={move} onPointerUp={() => (drag.current = null)} onPointerCancel={() => (drag.current = null)}>
      {[...under, ...tiles].map((tile) => {
        const count = 2 ** tile.z;
        const side = px / count + 0.6;
        return (
          <img
            key={name(tile)}
            src={mapTile(tile.z, tile.x, tile.y, tries.current.get(name(tile)))}
            alt=""
            draggable={false}
            loading="eager"
            onLoad={() => tile.z === z && settle(tile, true)}
            onError={() => settle(tile, false)}
            style={{ left: left(tile.x / count), top: top(tile.y / count), width: side, height: side, visibility: known.current.get(name(tile))?.came ? undefined : "hidden" }}
          />
        );
      })}
      <div
        className="yl-box"
        data-area-box
        role="group"
        tabIndex={0}
        aria-label={`${t(lang, "areaBox")}: ${measure.sides}, ${measure.area}`}
        style={{ left: west, top: north, width, height: width }}
        onPointerDown={start("move")}
        onKeyDown={step}
      >
        <span>
          {measure.sides}
          <b data-box-area>{measure.area}</b>
        </span>
        {(["nw", "ne", "sw", "se"] as const).map((k) => (
          <i key={k} data-corner={k} className={k} onPointerDown={start(k)} />
        ))}
      </div>
      <div className="yl-hud tr" onPointerDown={(e) => e.stopPropagation()}>
        <button type="button" data-map-in aria-label={t(lang, "zoomIn")} title={t(lang, "zoomIn")} onClick={() => zoomBy(1)}>
          <Plus size={14} />
        </button>
        <button type="button" data-map-out aria-label={t(lang, "zoomOut")} title={t(lang, "zoomOut")} onClick={() => zoomBy(-1)}>
          <Minus size={14} />
        </button>
        <button type="button" data-map-frame aria-label={t(lang, "frameBox")} title={t(lang, "frameBox")} onClick={frame}>
          <Crosshair size={14} />
        </button>
      </div>
      {(slow || (failed > 0 && !coming)) && (
        <div className="yl-map-loading" role="status" data-map-loading={coming ? "coming" : "failed"} onPointerDown={(e) => e.stopPropagation()}>
          {coming ? (
            <>
              <span>
                {t(lang, "mapLoading")} <b>{`${came + failed} / ${tiles.length}`}</b>
              </span>
              <progress max={tiles.length} value={came + failed} aria-label={t(lang, "mapLoading")} />
            </>
          ) : (
            <>
              <span>{t(lang, "mapMissing").replace("{n}", String(failed))}</span>
              <button type="button" data-map-retry onClick={retry}>
                <RotateCw size={13} /> {t(lang, "mapRetry")}
              </button>
            </>
          )}
        </div>
      )}
      <div className="yl-map-credit">{MAP_CREDIT}</div>
    </div>
  );
}
const clampX = (v: number) => Math.max(0, Math.min(1, v));
const clampY = (v: number) => Math.max(TOP, Math.min(1 - TOP, v));
