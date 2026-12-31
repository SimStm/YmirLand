// Areas of tens of kilometres: what they take, the import in pieces with its checklist, and the regions already here.
import { Download, PackageOpen, Trash2 } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { ApiError, api, feature, featureTask, type TaskState } from "../api";
import type { MapGaps, Result } from "../evaluate";
import { t, type StringKey } from "../i18n";
import { sizeOf, squareArea, type Bounds } from "../mercator";
import type { Lang } from "../types";
import { confirmBox } from "../ui";
import { Checklist, clock } from "./Checklist";
import type { Speed } from "./DownloadSpeed";
import { Gaps } from "./Gaps";

const CONTENT = ["none", "highways", "arterials", "main_roads", "streets", "roads", "everything"] as const;
type Content = (typeof CONTENT)[number];
type Suggestion = { tiles: number; tile_resolution: number; tile_m: number; spacing_m: number; measured_m: number; smooths: boolean };
type Plan = { side: number; spacing_m: number; width_m: number; pieces: number; cells: number; ask: boolean; cells_seconds: number; download_bytes: number; disk_bytes: number; free_bytes: number; fits: boolean; seconds: number; scale_error_percent: number; suggestion: Suggestion };
type Counted = { done: number; total: number; failed: Record<string, string> };
export type Region = { unity_memory?: UnityMemory; id: string; name: string; complete: boolean; side: number; width_m: number; spacing_m: number; bytes: number; request: Bounds & Record<string, unknown>; progress: Record<"elevation" | "imagery" | "vectors", Counted>; min_m?: number; max_m?: number; road_km?: number; buildings?: number };
type UnityMemory = { roads: number; whole_gb: number; part_gb: number; computer_gb: number; free_gb: number; exceeds: "computer" | "free" | null };
type Packed = { file: string; bytes: number; side: number; spacing_m: number; tiles: number; tile_resolution: number; unity_seconds: number; map_gaps?: MapGaps };

const size = (b: number) => (b >= 1e9 ? `${(b / 1e9).toFixed(1)} GB` : `${Math.max(1, Math.round(b / 1e6))} MB`);
const TILES = [1, 2, 4, 8, 16];
const SAMPLES = [33, 65, 129, 257, 513, 1025, 2049, 4097];
const LARGEST = 65537;

export function LargeRegion({ lang, box, place, elevation, imagery, detail, speed, onRunning, onUse, log }: { lang: Lang; box: Bounds; place: string; elevation: string; imagery: string; detail: number; speed: Speed; onRunning: (on: boolean) => void; onUse: (data: Result, name: string) => void; log: (level: "info" | "warn" | "error", text: string) => void }) {
  const T = (k: StringKey) => t(lang, k);
  const [spacing, setSpacing] = useState(20);
  const [content, setContent] = useState<Content>("main_roads");
  const [narrowest, setNarrowest] = useState(0);
  const [plan, setPlan] = useState<Plan>();
  const [problem, setProblem] = useState("");
  const [regions, setRegions] = useState<Region[]>([]);
  const [task, setTask] = useState<{ id: string; state?: TaskState } | null>(null);
  const [last, setLast] = useState<TaskState>(); // the checklist of the job that ended stays to be read
  const [error, setError] = useState("");
  const [tiles, setTiles] = useState<Record<string, [number, number]>>({});
  const [packed, setPacked] = useState<Record<string, Packed>>({});
  const square = squareArea(box);
  const request = { ...square, spacing, elevation, imagery, imagery_detail: detail, content, ...(narrowest > 0 && content !== "none" ? { min_road_width: narrowest } : {}) };
  const asked = JSON.stringify({ ...request, at_once: speed.at_once });

  const refresh = () => feature<{ regions: Region[] }>("list_regions").then((r) => setRegions(r.regions), () => {});
  useEffect(() => void refresh(), []);
  const latest = useRef("");
  useEffect(() => {
    latest.current = asked;
    setPlan(undefined);
    setProblem("");
    const timer = window.setTimeout(() => feature<Plan>("plan_region", JSON.parse(asked)).then((p) => latest.current === asked && setPlan(p), (e) => latest.current === asked && setProblem((e as Error).message)), 250);
    return () => window.clearTimeout(timer);
  }, [asked]);

  /** Run a long feature, following its checklist. Undefined when it was cancelled or failed. */
  const follow = async <R,>(name: string, args: Record<string, unknown>): Promise<R | undefined> => {
    const id = crypto.randomUUID();
    let state: TaskState | undefined;
    const read = () => api.task(id).then((s) => { state = s; setTask((x) => (x?.id === id ? { id, state: s } : x)); }, () => {});
    setTask({ id });
    setLast(undefined);
    setError("");
    onRunning(true);
    const timer = window.setInterval(read, 500);
    try {
      const made = await featureTask<R>(id, name, args);
      // Short stages begin and end between two readings.
      state = state && { ...state, checklist: state.checklist.map((c) => (c.state === "running" || c.state === "waiting" ? { ...c, state: "done", done: c.total } : c)) };
      return made;
    } catch (e) {
      if (e instanceof ApiError && e.data.cancelled) log("info", T("regionCancelled"));
      else {
        setError((e as Error).message);
        log("error", (e as Error).message);
      }
    } finally {
      window.clearInterval(timer);
      setLast(state);
      setTask(null);
      onRunning(false);
      void refresh();
    }
  };
  const bring = async (args: Record<string, unknown>) => {
    const made = await follow<Region>("import_region", { ...args, ...speed });
    if (made) log(made.complete ? "info" : "warn", `${made.name}: ${T(made.complete ? "regionReady" : "regionPartly")}`);
  };
  const many = (p: Plan) => T("regionMany").replace("{n}", String(p.cells)).replace("{t}", clock(p.cells_seconds));
  /** A long list of requests starts only after the person has read what it takes. */
  const ask = async (p: Plan) => {
    if (!p.ask || (await confirmBox({ title: T("regionManyTitle"), message: many(p), ok: T("regionManyGo"), cancel: T("cancel") })))
      await bring({ ...request, name: place || T("realMap"), confirmed: p.ask });
  };
  const memory = (m: UnityMemory) => {
    const say = (k: StringKey) => T(k).replace("{w}", String(Math.round(m.whole_gb))).replace("{n}", m.roads.toLocaleString(lang === "pt" ? "pt-BR" : "en")).replace("{p}", String(Math.round(m.part_gb))).replace("{c}", String(Math.round(m.computer_gb))).replace("{f}", String(Math.round(m.free_gb)));
    return `${say("regionMemory")} ${say(m.exceeds === "computer" ? "regionMemoryTotal" : "regionMemoryFree")}`;
  };
  const send = async (r: Region) => {
    const m = r.unity_memory;
    if (m?.exceeds && !(await confirmBox({ title: T("regionMemoryTitle"), message: `${memory(m)}\n\n${T("regionMemoryHow")}\n\n${T("regionMemoryOther")}`, ok: T("regionMemoryGo"), cancel: T("cancel") }))) return;
    const [count, samples] = tiles[r.id] ?? [0, 0];
    const made = await follow<Packed>("export_region", { region: r.id, tiles: count, tile_resolution: samples });
    if (made) {
      setPacked((p) => ({ ...p, [r.id]: made }));
      log("info", `${T("regionPacked")} ${made.file}`);
    }
  };
  const use = (r: Region) => feature<Result>("read_region", { region: r.id, land: true }).then((data) => onUse(data, r.name), (e) => setError((e as Error).message));
  const remove = async (r: Region) => {
    if (await confirmBox({ title: `${T("regionDelete")}: ${r.name}`, message: `${T("regionDeleteAsk")} ${size(r.bytes)}.`, ok: T("regionDelete"), cancel: T("cancel"), danger: true }))
      await feature("delete_region", { region: r.id }).then(refresh, (e) => setError((e as Error).message));
  };
  const state = task?.state ?? last;
  const s = plan?.suggestion;
  const advice = (x: Suggestion) => `${x.tiles} × ${x.tiles} · ${x.tile_resolution} × ${x.tile_resolution} · ${(x.tile_m / 1000).toFixed(2)} km`;
  return (
    <div data-large-region>
      <fieldset disabled={!!task}>
        <label title={T("regionSpacingHelp")}>
          {T("regionSpacing")}
          <input type="number" data-spacing min={0.25} max={1000} step="any" value={spacing} onChange={(e) => +e.target.value >= 0.25 && +e.target.value <= 1000 && setSpacing(+e.target.value)} />
        </label>
        <label title={T("regionContentHelp")}>
          {T("regionContent")}
          <select data-content value={content} onChange={(e) => setContent(e.target.value as Content)}>
            {CONTENT.map((k) => (
              <option key={k} value={k}>
                {T(`content_${k}`)}
              </option>
            ))}
          </select>
        </label>
        {content !== "none" && (
          <label title={T("regionMinWidthHelp")}>
            {T("regionMinWidth")}
            <input type="number" data-min-road min={0} max={30} step={0.5} value={narrowest} onChange={(e) => +e.target.value >= 0 && +e.target.value <= 30 && setNarrowest(+e.target.value)} />
          </label>
        )}
        <small>{T("regionSources")}</small>
      </fieldset>
      {problem && (
        <small role="alert" className="warn" data-plan-error>
          {problem}
        </small>
      )}
      {plan && (
        <dl className="yl-plan" data-plan>
          <dt>{T("regionGrid")}</dt>
          <dd>
            {sizeOf(plan.width_m, lang).sides} · {sizeOf(plan.width_m, lang).area} · {plan.side} × {plan.side} · {plan.spacing_m.toFixed(1)} m
          </dd>
          <dt>{T("regionPieces")}</dt>
          <dd>
            {plan.pieces}
          </dd>
          {plan.cells > 0 && (
            <>
              <dt>{T("regionRequests")}</dt>
              <dd className={plan.ask ? "warn" : ""} data-requests>
                {plan.cells} · ≈ {clock(plan.cells_seconds)}
              </dd>
            </>
          )}
          <dt>{T("regionDownload")}</dt>
          <dd>≈ {size(plan.download_bytes)}</dd>
          <dt>{T("regionDisk")}</dt>
          <dd className={plan.fits ? "" : "warn"}>
            {size(plan.disk_bytes)} · {size(plan.free_bytes)} {T("regionFree")}
          </dd>
          <dt>{T("regionTime")}</dt>
          <dd>≈ {clock(plan.seconds)}</dd>
          <dt>{T("regionSuggestion")}</dt>
          <dd data-suggestion>{advice(plan.suggestion)}</dd>
        </dl>
      )}
      {s && (
        <small>
          {T("regionWhy")} {s.measured_m.toFixed(1)} m{s.smooths ? T("regionSmooths") : "."}
        </small>
      )}
      {plan && plan.scale_error_percent >= 0.5 && (
        <small role="alert" className="warn" data-scale-error>
          {T("regionScale")} {plan.scale_error_percent.toFixed(1)}%.
        </small>
      )}
      {plan?.ask && (
        <small role="status" className="warn" data-many-requests>
          {many(plan)}
        </small>
      )}
      {task ? (
        <button type="button" data-cancel-region onClick={() => void api.cancelTask(task.id).catch(() => {})}>
          {T("cancel")}
        </button>
      ) : (
        <button type="button" className="primary" data-import-region disabled={!plan?.fits} onClick={() => plan && void ask(plan)}>
          <Download size={14} /> {T("regionImport")}
        </button>
      )}
      {error && (
        <small role="alert" className="warn" data-region-error>
          {error}
        </small>
      )}
      {state && <Checklist items={state.checklist} lang={lang} />}
      {!!regions.length && <h4>{T("regionsHere")}</h4>}
      {regions.map((r) => {
        const [count, samples] = tiles[r.id] ?? [0, 0];
        const failed = Object.values(r.progress).reduce((n, p) => n + Object.keys(p.failed).length, 0);
        const set = (a: number, b: number) => setTiles((x) => ({ ...x, [r.id]: [a, a && (b - 1) * a + 1 > LARGEST ? 0 : b] }));
        return (
          <article key={r.id} className="yl-region" data-region={r.id} data-complete={r.complete || undefined}>
            <strong>{r.name}</strong>
            <small>
              {sizeOf(r.width_m, lang).sides} · {r.side} × {r.side} · {r.spacing_m.toFixed(1)} m · {size(r.bytes)}
              {r.max_m !== undefined && ` · ${r.min_m!.toFixed(0)} – ${r.max_m.toFixed(0)} m`}
              {!!r.road_km && ` · ${Math.round(r.road_km)} km ${T("regionRoads")}`}
              {!!r.buildings && ` · ${r.buildings} ${T("cityBuildingsYL")}`}
            </small>
            {r.unity_memory?.exceeds && (
              <small role="status" className="warn" data-unity-memory title={`${T("regionMemoryHow")} ${T("regionMemoryOther")}`}>
                {memory(r.unity_memory)}
              </small>
            )}
            {!r.complete && (
              <small role="status" className="warn">
                {T("regionPartly")} {r.progress.elevation.done + r.progress.imagery.done + r.progress.vectors.done} / {r.progress.elevation.total + r.progress.imagery.total + r.progress.vectors.total}
                {failed > 0 && ` · ${failed} ${T("regionFailed")}`}
              </small>
            )}
            <fieldset disabled={!!task}>
              {r.max_m !== undefined && (
                <>
                  <label>
                    {T("unityTilesYL")}
                    <select data-region-tiles value={count} onChange={(e) => set(+e.target.value, samples)}>
                      <option value={0}>{T("regionSuggested")}</option>
                      {TILES.map((n) => (
                        <option key={n} value={n}>
                          {n} × {n}
                        </option>
                      ))}
                    </select>
                  </label>
                  {count > 0 && (
                    <label>
                      {T("tileSizeYL")}
                      <select data-region-samples value={samples} onChange={(e) => set(count, +e.target.value)}>
                        <option value={0}>Auto</option>
                        {SAMPLES.filter((n) => (n - 1) * count + 1 <= LARGEST).map((n) => (
                          <option key={n} value={n}>
                            {n} × {n}
                          </option>
                        ))}
                      </select>
                    </label>
                  )}
                </>
              )}
              <div className="yl-region-actions">
                {!r.complete && (
                  <button type="button" data-continue-region onClick={() => void bring({ ...r.request, name: r.name, confirmed: true })}>
                    {T("regionContinue")}
                  </button>
                )}
                {r.max_m !== undefined && (
                  <>
                    <button type="button" data-export-region onClick={() => void send(r)}>
                      <PackageOpen size={13} /> Unity
                    </button>
                    <button type="button" data-use-region onClick={() => void use(r)}>
                      {T("useNewProject")}
                    </button>
                  </>
                )}
                <button type="button" data-delete-region title={T("regionDelete")} aria-label={`${T("regionDelete")}: ${r.name}`} onClick={() => void remove(r)}>
                  <Trash2 size={13} />
                </button>
              </div>
            </fieldset>
            {packed[r.id] && (
              <small data-region-file>
                {T("regionPacked")} <code>{packed[r.id].file}</code> · {size(packed[r.id].bytes)} · {packed[r.id].side} × {packed[r.id].side} · {T("timeUnity")}: ≈ {clock(packed[r.id].unity_seconds)}
              </small>
            )}
            <Gaps gaps={packed[r.id]?.map_gaps} lang={lang} />
          </article>
        );
      })}
    </div>
  );
}
