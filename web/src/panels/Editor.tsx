// A view: one node of the graph as 3D relief or as a flat picture. It follows the selection, or stays on a pinned node
// or on the final output. Drawing nodes (roads, rivers, painted masks) are drawn on the flat picture.
import { Camera, Download, Eye, Footprints, Images, Pin, RotateCw, SlidersHorizontal } from "lucide-react";
import { Popover } from "radix-ui";
import { useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { ContextArea, type MenuEntry } from "../components/Shell";
import { creditLines } from "../credits";
import { useEvaluation, type Report } from "../evaluate";
import { chain, reliefOf, type ChangeGraph } from "../focus";
import { t, type StringKey } from "../i18n";
import { connectMissing, missing } from "../terrainGraph";
import { catalog, defaults, groundWidth, type TerrainGraph } from "../items";
import type { EditorCfg } from "../prefs";
import { useRamps } from "../ramps";
import type { Lang } from "../types";
import { Tip } from "../ui";
import { MASK_COLOURS, dress, hillshade, imageUrl, jsonUrl, metresPerUnit, spanMetres, tintMask, type MaskColour } from "../viewport";
import { Display } from "./Display";
import { Landscape, type Stage } from "./Landscape";
import { Photo } from "./Photo";
import type { View } from "./TerrainPanels";

/** What a view shows: the selected node (null), the final output, or a node of its own. */
export type PinTo = null | "final" | number;
export const DRAWN: string[] = ["roadYL", "pathYL", "maskPaint", "brushYL"];

export interface EditorProps {
  id: string;
  lang: Lang;
  cfg: EditorCfg;
  onCfg: (patch: Partial<EditorCfg>) => void;
  /** the document's graph: `output` is the final output */
  graph: TerrainGraph;
  selected: number;
  pin: PinTo;
  onPin: (p: PinTo) => void;
  change: ChangeGraph;
  terrain?: typeof defaults;
  view: View;
  setView: (v: View) => void;
  /** menu of the flat picture */
  canvasMenu: () => MenuEntry[];
  /** drawing nodes are drawn in this view */
  draws: boolean;
  onReport?: (r: Report) => void;
  onError?: (node: number, message: string) => void;
  /** the first 3D view gives the project its picture */
  /** extra buttons (the floating view's close) */
  extra?: ReactNode;
}

const none: string[] = [];
const save = (name: string, href: string) => {
  const a = document.createElement("a");
  a.download = name;
  a.href = href;
  a.click();
};

export default function Editor(p: EditorProps) {
  const { lang, graph, view, cfg } = p;
  const T = (key: StringKey) => t(lang, key);
  const settings = p.terrain ?? defaults;
  const node = p.pin === "final" ? graph.output : typeof p.pin === "number" && p.pin < graph.nodes.length ? p.pin : p.selected;
  const active = graph.nodes[node];
  const kind = catalog[active.op].out;
  const drawing = p.draws && DRAWN.includes(active.op) && node === p.selected;
  const flat = cfg.mode === "2d" || drawing;
  const widthM = groundWidth(graph, view.width);
  const shading = (view.fullLighting ?? true) ? widthM : undefined;

  const main = useEvaluation({ graph, node, settings, samples: view.samples, shading, ground: widthM }, p.onReport);
  // A mask or a colour is easier to read on its relief: draped in 3D, over the shaded relief in 2D.
  const relief = kind !== "h" && view.drape ? reliefOf(graph, node) : null;
  const under = useEvaluation(relief === null ? null : { graph, node: relief, settings, samples: view.samples, shading, ground: widthM });
  useEffect(() => p.onError?.(node, main.error), [main.error, node]);

  const ramps = useRamps();
  const [tinted, setTinted] = useState<string>();
  const data = main.data;
  const shown = data?.kind ?? "h";
  // What the node itself looks like; the previous node's picture must not land on the new relief.
  const settled = !!data && shown === kind;
  useEffect(() => {
    if (shown !== "m" || !data) return setTinted(undefined);
    let live = true;
    const name = view.maskColour in MASK_COLOURS ? (view.maskColour as MaskColour) : "grey";
    tintMask(data.png, name).then((s) => live && setTinted(s), () => live && setTinted(undefined));
    return () => {
      live = false;
    };
  }, [data, shown, view.maskColour]);
  const ground = relief === null ? data : under.data;
  const palette = useMemo(() => {
    if (!data || shown !== "h" || data.texture || view.palette === "export" || !ramps) return undefined;
    const find = (id: string) => ramps.ramps.find((r) => r.id === id);
    const own = find(view.palette);
    return own ? dress(data, widthM, own) : dress(data, widthM, find("southern-range") ?? ramps.ramps[0], find("granite"));
  }, [data, shown, view.palette, widthM, ramps]);
  const shade = useMemo(() => (flat && ground && (ground.kind ?? "h") === "h" ? hillshade(ground, widthM) : undefined), [flat, ground, widthM]);
  const own = data && (shown === "m" ? tinted : shown === "t" ? data.texture ?? data.png : data.texture ?? palette ?? data.albedo);
  const threeD = flat ? undefined : shown === "h" ? data : view.drape && relief !== null ? under.data : undefined;
  const displayOnly = settled && shown === "h" && !data.texture && view.palette !== "export" && !!palette;

  const attributed = useMemo(() => {
    const seen = new Set<number>();
    const visit = (i: number): boolean => {
      if (seen.has(i)) return false;
      seen.add(i);
      const n = graph.nodes[i];
      if (n.credits) return true;
      const from = n.bypass ? [n.a] : n.op === "switchYL" ? [n.amount < 50 ? n.a : n.b] : [n.a, n.b, n.mask, n.c];
      return from.some((j) => j !== undefined && visit(j));
    };
    return visit(node);
  }, [graph, node]);
  const lines = useMemo(() => (attributed ? creditLines(graph.nodes.map((n) => n.credits)) : none), [attributed, graph.nodes]);

  const stage = useRef<Stage | null>(null);
  const [spin, setSpin] = useState(false);
  const [walk, setWalk] = useState(false);
  const [photo, setPhoto] = useState(false);
  const [cursor, setCursor] = useState("");
  useEffect(() => setPhoto(false), [threeD]);
  const giveStage = (s: Stage | null) => {
    stage.current = s;
  };
  const quickPhoto = () => {
    const source = stage.current;
    if (!source) return;
    source.draw();
    const canvas = source.renderer.domElement;
    const picture = document.createElement("canvas");
    const foot = lines.length ? 50 : 0;
    picture.width = canvas.width;
    picture.height = canvas.height + foot;
    const ctx = picture.getContext("2d")!;
    ctx.drawImage(canvas, 0, 0);
    if (foot) {
      ctx.fillStyle = "#111a25";
      ctx.fillRect(0, canvas.height, canvas.width, foot);
      ctx.font = "13px sans-serif";
      ctx.fillStyle = "#ffffff";
      lines.forEach((v, i) => ctx.fillText(v, 10, canvas.height + 19 + i * 19, canvas.width - 20));
    }
    save("YmirLand-view.png", picture.toDataURL("image/png"));
  };
  const sideView = () => {
    const s = stage.current;
    if (!s || !threeD?.displacement) return;
    setSpin(false);
    const [x, z] = threeD.displacement.direction;
    const y = ((threeD.max_m - (threeD.world_range ? 0 : threeD.min_m)) / metresPerUnit(threeD, widthM)) * (view.vertical / 200);
    s.controls.target.set(0, y, 0);
    s.camera.position.set(-z * 2.55, y + 0.04, x * 2.55);
    s.controls.update();
    s.draw();
  };

  /** The flat picture: a height as map (its colours over the shaded relief), shading or grey levels; the rest over the relief. */
  const picture = (): { image: string; backdrop?: string; blend?: boolean } => {
    const plain = imageUrl(data!.png);
    if (shown !== "h") return { image: imageUrl(own ?? data!.png), backdrop: relief === null ? undefined : shade };
    if (view.flatHeight === "height" || !shade) return { image: plain };
    if (view.flatHeight === "shade" || !own) return { image: shade };
    return texture ? { image: imageUrl(texture) } : { image: imageUrl(own), backdrop: shade, blend: true };
  };
  const label = (i: number) => `${i + 1} · ${graph.nodes[i].label || T(graph.nodes[i].op)}`;
  // The usual reason for an error is an input nobody connected; the app can connect it.
  const loose = main.error ? chain(graph, node).find((i) => !graph.nodes[i].bypass && missing(graph.nodes, i).length) : undefined;
  const attempt = loose === undefined ? undefined : connectMissing(graph, node);
  const fixed = attempt && missing(attempt.nodes, loose!).length < missing(graph.nodes, loose!).length ? attempt : undefined;
  const downloads = data && !main.pending;
  const texture = data?.texture;
  return (
    <div className="yl-view" data-editor={p.id} data-mode={flat ? "2d" : "3d"} data-node-shown={node} style={{ "--zoom": cfg.zoom / 100 } as React.CSSProperties}>
      {threeD && (shown === "h" || own) ? (
        <Landscape data={threeD} colour={own} view={view} lang={lang} widthM={widthM} zoom={Math.min(400, cfg.zoom)} grid={cfg.grid} spin={spin && !walk} walk={walk && !photo} onWalkEnd={() => setWalk(false)} onStage={giveStage} />
      ) : data ? (
        <Flat menu={p.canvasMenu} {...picture()} grid={cfg.grid} alt={T("viewYL")} onCell={(x, y) => setCursor(x < 0 ? "" : `${T("colYL")} ${x} · ${T("rowYL")} ${y}`)}>
          {drawing && <Drawing points={active.points} op={active.op} onPoints={(points) => p.change({ ...graph, nodes: graph.nodes.map((n, i) => (i === node ? { ...n, points } : n)), output: node })} />}
        </Flat>
      ) : null}

      {photo && stage.current && <Photo frame={stage.current} lang={lang} credits={lines} close={() => setPhoto(false)} />}

      <div className="yl-hud tl">
        <Tip text={T("viewShowsHelp")}>
          <label className="yl-shows" data-pinned={p.pin !== null || undefined}>
            {p.pin === null ? <Eye size={13} /> : <Pin size={13} />}
            <select data-view-node aria-label={T("viewShows")} value={p.pin === null ? "" : String(p.pin)} onChange={(e) => p.onPin(e.target.value === "" ? null : e.target.value === "final" ? "final" : +e.target.value)}>
              <option value="">
                {T("viewSelection")} · {label(p.selected)}
              </option>
              <option value="final">
                {T("finalOutput")} · {label(graph.output)}
              </option>
              <optgroup label={T("viewPin")}>
                {graph.nodes.map((_, i) => (
                  <option key={i} value={i}>
                    {label(i)}
                  </option>
                ))}
              </optgroup>
            </select>
          </label>
        </Tip>
        {displayOnly && !flat && <span className="yl-chip">{T("displayOnly")}</span>}
      </div>
      <div className="yl-hud tr">
        {(["3d", "2d"] as const).map((m) => (
          <button type="button" key={m} data-mode-button={m} aria-pressed={(flat ? "2d" : "3d") === m} disabled={drawing && m === "3d"} onClick={() => p.onCfg({ mode: m })}>
            {m.toUpperCase()}
          </button>
        ))}
        {p.extra}
      </div>
      {lines.length > 0 && data && (
        <div className="yl-credits">
          {lines.map((s) => (
            <div key={s}>{s}</div>
          ))}
        </div>
      )}
      {drawing && <div className="yl-hint">{T(active.op === "pathYL" ? "pathHelpYL" : "drawYL")}</div>}
      {main.error && (
        <div className="yl-hint" role="alert" data-view-error>
          {loose === undefined ? main.error : `${label(loose)}: ${T("portEmpty")} ${missing(graph.nodes, loose).map((k) => k.toUpperCase()).join(", ")}`}
          {loose !== undefined && fixed !== undefined && (
            <button type="button" data-connect onClick={() => p.change({ ...fixed, output: p.selected })}>
              {T("connectForMe")}
            </button>
          )}
        </div>
      )}
      {main.pending && <div className="yl-progress" />}
      <div className="yl-hud bl">
        {data && !main.pending && !main.error && (
          <span data-ready className="yl-range">
            {shown === "t"
              ? T("textureYL")
              : shown === "m"
                ? T("maskYL")
                : `${data.min_m.toFixed(1)} – ${data.max_m.toFixed(1)} m · ↔ ${Math.round(spanMetres(data, widthM))} m · ${view.vertical === 100 ? "1:1" : "×" + (view.vertical / 100).toFixed(2)}`}
            {cursor && ` · ${cursor}`}
          </span>
        )}
      </div>
      <div className="yl-hud br">
        {threeD?.displacement && (
          <button type="button" data-side-view onClick={sideView}>
            {T("profileViewYL")}
          </button>
        )}
        {threeD && (
          <>
            <Tip text={T("turnYL")}>
              <button type="button" data-spin aria-label={T("turnYL")} aria-pressed={spin} onClick={() => setSpin(!spin)}>
                <RotateCw size={14} />
              </button>
            </Tip>
            {!threeD.displacement && (
              <Tip text={T("walkMode")}>
                <button type="button" data-walk aria-label={T("walkMode")} aria-pressed={walk} onClick={(e) => { e.currentTarget.blur(); setWalk(!walk); }}>
                  <Footprints size={14} />
                </button>
              </Tip>
            )}
            <Tip text={T("captureYL")}>
              <button type="button" data-quick-photo aria-label={T("captureYL")} onClick={quickPhoto}>
                <Camera size={14} />
              </button>
            </Tip>
            <Tip text={T("photoTitleYL")}>
              <button
                type="button"
                data-photo
                aria-label={T("photoTitleYL")}
                onClick={() => {
                  setSpin(false);
                  setPhoto(true);
                }}
              >
                <Images size={14} />
              </button>
            </Tip>
          </>
        )}
        <Card label={T("downloads")} hook="downloads" icon={<Download size={14} />} disabled={!downloads}>
          {downloads && (
            <div className="yl-downloads">
              <strong>{label(node)}</strong>
              {shown === "h" && (
                <a download="YmirLand.png" href={imageUrl(data.png)}>
                  PNG · 16 bit
                </a>
              )}
              {shown === "m" && (
                <a download="mask.png" href={imageUrl(data.png)}>
                  {T("maskYL")} · PNG
                </a>
              )}
              {texture && (
                <a download={texture.startsWith("/9j/") ? "surface.jpg" : "surface.png"} href={imageUrl(texture)}>
                  {T("textureSave")}
                </a>
              )}
              <a download="YmirLand.json" href={jsonUrl(data.metadata ?? { ...settings, graph: { ...graph, output: node }, min_m: data.min_m, max_m: data.max_m })}>
                {T("metadataYL")}
              </a>
            </div>
          )}
        </Card>
        <Card label={T("displayCard")} hook="display" icon={<SlidersHorizontal size={14} />} text>
          <Display lang={lang} view={view} setView={p.setView} flat={flat} pose={() => stage.current?.pose() ?? null} setPose={(q) => stage.current?.setPose(q)} relief={data ? (data.max_m - data.min_m) / spanMetres(data, widthM) : 0} />
        </Card>
      </div>
    </div>
  );
}

function Card({ label, hook, icon, children, disabled, text }: { label: string; hook: string; icon: ReactNode; children: ReactNode; disabled?: boolean; text?: boolean }) {
  return (
    <Popover.Root>
      <Popover.Trigger asChild>
        <button type="button" data-open={hook} aria-label={label} title={label} disabled={disabled}>
          {icon}
          {text && <span>{label}</span>}
        </button>
      </Popover.Trigger>
      <Popover.Portal>
        <Popover.Content className="popover yl-popover" side={hook === "display" ? "right" : "top"} align="end" sideOffset={12} collisionPadding={{ top: 54, right: 10, bottom: 30, left: 10 }} data-card={hook}>
          {children}
        </Popover.Content>
      </Popover.Portal>
    </Popover.Root>
  );
}

/** A picture fitted to the panel, scaled by the view's zoom and dragged with the mouse when it is larger. */
function Flat({ menu, image, backdrop, blend, grid, alt, onCell, children }: { menu: () => MenuEntry[]; image: string; backdrop?: string; blend?: boolean; grid: boolean; alt: string; onCell: (x: number, y: number) => void; children?: ReactNode }) {
  const img = useRef<HTMLImageElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const from = useRef<{ x: number; y: number; left: number; top: number } | null>(null);
  return (
    <ContextArea name="view" entries={menu}>
      <div
        className="yl-flatbox"
        ref={box}
        onPointerDown={(e) => {
          const el = box.current!;
          if (children || e.button > 1) return;
          from.current = { x: e.clientX, y: e.clientY, left: el.scrollLeft, top: el.scrollTop };
        }}
        onPointerUp={() => (from.current = null)}
        onPointerLeave={() => {
          from.current = null;
          onCell(-1, -1);
        }}
        onPointerMove={(e) => {
          const start = from.current;
          if (start) box.current!.scrollTo(start.left - e.clientX + start.x, start.top - e.clientY + start.y);
          const el = img.current;
          if (!el?.naturalWidth) return;
          const r = el.getBoundingClientRect();
          const x = Math.floor(((e.clientX - r.left) / r.width) * el.naturalWidth);
          const y = Math.floor(((e.clientY - r.top) / r.height) * el.naturalHeight);
          if (x < 0 || y < 0 || x >= el.naturalWidth || y >= el.naturalHeight) onCell(-1, -1);
          else onCell(x, y);
        }}
      >
        <div className="yl-flatpic" data-grid={grid || undefined}>
          {backdrop && <img src={backdrop} alt="" draggable={false} />}
          <img ref={img} className={backdrop ? (blend ? "blend" : "over") : ""} src={image} alt={alt} draggable={false} />
          {children}
        </div>
      </div>
    </ContextArea>
  );
}

type Points = [number, number][];
function Drawing({ points, op, onPoints }: { points?: Points; op: string; onPoints: (p: Points) => void }) {
  const knot = useRef(-1);
  const line = useRef<Points>([]);
  const text = (list?: Points) => list?.map(([x, y]) => x * 100 + "," + y * 100).join(" ");
  const place = (e: React.PointerEvent<SVGSVGElement>): [number, number] => {
    const r = e.currentTarget.getBoundingClientRect();
    const clamp = (v: number) => Math.max(0, Math.min(1, v));
    return [clamp((e.clientX - r.left) / r.width), clamp((e.clientY - r.top) / r.height)];
  };
  return (
    <svg
      className="yl-draw"
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        const hit = (e.target as SVGElement).dataset.knot;
        knot.current = hit === undefined ? -1 : +hit;
        line.current = hit === undefined ? [place(e)] : [...(points ?? [])];
      }}
      onPointerMove={(e) => {
        if (!e.currentTarget.hasPointerCapture(e.pointerId) || line.current.length >= 2048) return;
        if (knot.current >= 0) line.current[knot.current] = place(e);
        else line.current.push(place(e));
        e.currentTarget.firstElementChild?.setAttribute("points", text(line.current)!);
      }}
      onPointerUp={() => {
        const all = line.current;
        const step = Math.ceil(all.length / 24);
        onPoints(op === "pathYL" && all.length > 24 ? all.filter((_, i) => i % step === 0 || i === all.length - 1) : all);
      }}
    >
      <polyline stroke="var(--accent)" fill="none" strokeWidth=".6" points={text(points)} />
      {op === "pathYL" && points?.map(([x, y], i) => <circle key={i} data-knot={i} cx={x * 100} cy={y * 100} r="1.25" fill="var(--c-amber)" />)}
    </svg>
  );
}
