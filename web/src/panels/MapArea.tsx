// The Real map area: find a place, draw the area on the world map, choose the sources, then use the result as a new
// project, in the open graph or in its place. Searches only when asked (Enter or the button): the address service does
// not allow searching while typing.
import { Box, Download, Layers, Map as MapIcon, Search } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { ApiError, api, feature, featureTask, type TaskState } from "../api";
import { creditLines } from "../credits";
import type { LandMap, Result } from "../evaluate";
import { t, type StringKey } from "../i18n";
import type { TerrainGraph } from "../items";
import { MAX_TILES, bestZoom, boxAround, sideMetres, sizeOf, squareArea, tilesAt, type Bounds } from "../mercator";
import { setPrefs, usePrefs, type Prefs } from "../prefs";
import type { Lang } from "../types";
import { Segmented, Spinner } from "../ui";
import { VECTOR_SOURCES, afterMain, choicesAt, chooseVector, fallbacksFor, vectorChoices, type VectorSource } from "../vectorSources";
import { imageUrl, jsonUrl, spanMetres } from "../viewport";
import { Checklist } from "./Checklist";
import { CityOverlay } from "./CityOverlay";
import { DownloadSpeed, useSpeed } from "./DownloadSpeed";
import { Landscape } from "./Landscape";
import { Gaps } from "./Gaps";
import { LargeRegion } from "./LargeRegion";
import { OwnSources } from "./OwnSources";
import type { View } from "./TerrainPanels";
import { WorldMap } from "./WorldMap";

type Place = { lat: string; lon: string; display_name: string };
interface Source {
  id: string;
  /** the user's own service (list_sources) and its name */
  custom?: boolean;
  name?: string;
  worldwide: boolean;
  max_zoom: number;
  needs_key: boolean;
  key_saved: boolean;
  possible: boolean;
}
type Sources = { elevation: Source[]; imagery: Source[] };
export type UseArea = "project" | "add" | "replace";

const NAMES: Record<string, string> = {
  terrarium: "Terrarium · AWS", copernicus: "Copernicus GLO-30 · AWS", usgs3dep: "USGS 3DEP", ahn: "AHN", ign: "IGN RGE ALTI", nrw: "DGM1 NRW",
  bavaria: "DGM1 Bayern", maptiler: "MapTiler", opentopography: "OpenTopography COP30", eox: "Sentinel-2 · EOX", sentinel2: "Sentinel-2 · AWS", naip: "NAIP", pdok: "PDOK Luchtfoto",
  ign_ortho: "IGN BD ORTHO", nrw_dop: "NRW DOP", bavaria_dop: "Bayern DOP", geosampa: "GeoSampa",
};
const REGION: Record<string, StringKey> = {
  sentinel2: "worldSceneYL",
  usgs3dep: "usOnlyYL", ahn: "nlOnlyYL", ign: "frOnlyYL", nrw: "nrwOnlyYL", bavaria: "byOnlyYL",
  naip: "usAerialYL", pdok: "nlAerialYL", ign_ortho: "frAerialYL", nrw_dop: "nrwAerialYL", bavaria_dop: "byAerialYL", geosampa: "spAerial",
};
const AERIAL = ["naip", "pdok", "ign_ortho", "nrw_dop", "bavaria_dop", "geosampa", "maptiler"];
const START: Bounds = boxAround(-22.948, -43.18, 3400);

/** The nodes a real area becomes: relief, picture and both together. */
export function areaGraph(data: Result, name: string): TerrainGraph {
  const credits = JSON.stringify(data.metadata);
  const width_m = data.metadata?.width_m ?? Math.round(spanMetres(data, 0) * 100) / 100;
  const label = name.slice(0, 48) || undefined;
  return {
    nodes: [
      { op: "heightfile", amount: 100, image: data.png, low: data.min_m, high: data.max_m, width_m, credits, label },
      { op: "textureFile", amount: 100, image: data.texture, credits },
      { op: "surfaceYL", amount: 100, a: 0, b: 1 },
      // What covers the ground hangs beside the output: the export finds it, and its settings correct it.
      ...(data.land ? [{ op: "textureFile", amount: 100, image: data.land, credits }, { op: "landYL", amount: 0, a: 3 }] : []),
    ],
    output: 2,
  } as TerrainGraph;
}

/** "If it fails, use": one select per fallback of `order` (the main source first), and one more to add another. */
function Reserve({ kind, order, all, name, lang, onChange }: { kind: "elevation" | "imagery"; order: string[]; all: Source[]; name: (id: string) => string; lang: Lang; onChange: (fallbacks: string[]) => void }) {
  return [...order, ""].slice(1, 4).map((id, i) => {
    const slot = i + 1;
    const choices = choicesAt(order, slot, all.map((s) => s.id));
    return (
      !!choices.length && (
        <label key={slot} title={t(lang, "fallbackHint")}>
          {t(lang, i ? "fallbackThen" : "vectorFallbackYL")}
          <select data-reserve={`${kind}-${slot}`} value={id} onChange={(e) => onChange(chooseVector(order, slot, e.target.value).slice(1))}>
            <option value="">{t(lang, "vectorNoFallbackYL")}</option>
            {choices.map((c) => (
              <option key={c} value={c}>
                {name(c)}
              </option>
            ))}
          </select>
        </label>
      )
    );
  });
}

/** How much of the area each class covers, with the colour it has in the picture of the map. */
function LandShares({ land, lang }: { land: LandMap; lang: Lang }) {
  const found = land.classes.filter((c) => (land.percent[c.name] ?? 0) >= 0.5).sort((a, b) => land.percent[b.name] - land.percent[a.name]);
  return (
    <small className="yl-land" data-land-shares title={land.credit}>
      {found.map((c) => (
        <span key={c.id}>
          <i style={{ background: c.color }} /> {lang === "pt" ? c.namePt : c.name} {Math.round(land.percent[c.name])}%
        </span>
      ))}
    </small>
  );
}

export default function MapArea({ lang, view, graph, onUse, log }: { lang: Lang; view: View; graph: TerrainGraph; onUse: (mode: UseArea, made: TerrainGraph, name: string) => void; log: (level: "info" | "warn" | "error", text: string) => void }) {
  const T = (k: StringKey) => t(lang, k);
  const { vectorSources, elevationFallbacks, imageryFallbacks } = usePrefs();
  const [own, setOwn] = useState(false);
  const [ownRev, setOwnRev] = useState(0);
  const [query, setQuery] = useState("");
  const [places, setPlaces] = useState<Place[] | null>(null);
  const [searching, setSearching] = useState(false);
  const [place, setPlace] = useState("");
  const [box, setBoxState] = useState<Bounds>(START);
  const [focus, setFocus] = useState(0);
  const [zoom, setZoom] = useState(0); // 0 = automatic
  const [src, setSrc] = useState({ elevation: "terrarium", imagery: "eox", imagery_detail: 0, buildings: "osm" });
  const [vectors, setVectors] = useState(false);
  const [forest, setForest] = useState(0);
  const [land, setLand] = useState(true);
  const [photoTrees, setPhotoTrees] = useState(false);
  const [bareGround, setBareGround] = useState(true);
  const [mirror, setMirror] = useState(true);
  const [sources, setSources] = useState<Sources | null>(null);
  const [data, setData] = useState<Result>();
  const [overlay, setOverlay] = useState(true);
  const [show, setShow] = useState<"map" | "photo" | "3d">("map");
  const [error, setError] = useState("");
  const [task, setTask] = useState<{ id: string; state?: TaskState } | null>(null);
  const [mode, setMode] = useState<"area" | "region">("area");
  const [bringing, setBringing] = useState(false); // a large region is on its way
  const large = mode === "region";
  const [speed, setSpeed] = useSpeed();
  const running = !!task || bringing;

  const setBox = (b: Bounds) => {
    setBoxState(b);
    setData(undefined);
    setShow("map");
  };
  const change = (patch: Partial<typeof src>) => {
    setSrc({ ...src, ...patch });
    setData(undefined);
    setShow("map");
  };
  // Which sources cover this area (from the core, no network).
  const area = useRef(0);
  useEffect(() => {
    const mine = ++area.current;
    const timer = window.setTimeout(() => feature<Sources>("area_sources", { ...box }).then((r) => mine === area.current && setSources(r), () => {}), 200);
    return () => window.clearTimeout(timer);
  }, [box, ownRev]);
  const usable = (s?: Source) => !!s && s.possible && (!s.needs_key || s.key_saved);
  const pick = (kind: "elevation" | "imagery", first: string) => (!sources || usable(sources[kind].find((s) => s.id === src[kind])) ? src[kind] : first);
  const elevation = pick("elevation", "terrarium");
  const imagery = pick("imagery", "eox");
  const answers = (kind: "elevation" | "imagery") => (id: string) => !sources || usable(sources?.[kind].find((s) => s.id === id));
  const elevationReserve = fallbacksFor(elevation, elevationFallbacks, answers("elevation"));
  const imageryReserve = fallbacksFor(imagery, imageryFallbacks, answers("imagery"));
  const label = (id: string) => NAMES[id] ?? [...(sources?.elevation ?? []), ...(sources?.imagery ?? [])].find((s) => s.id === id)?.name ?? id;
  const photoSource = sources?.imagery.find((s) => s.id === imagery);
  const aerial = AERIAL.includes(imagery) || (!!photoSource?.custom && photoSource.max_zoom >= 18);
  const reserve = (patch: Partial<Prefs>) => {
    setPrefs(patch);
    setData(undefined);
    setShow("map");
  };
  const maxZoom = sources?.elevation.find((s) => s.id === elevation)?.max_zoom ?? 15;
  const auto = bestZoom(box, maxZoom);
  const used = zoom ? Math.min(zoom, maxZoom) : auto;
  const tooFine = tilesAt(box, used) > MAX_TILES;
  const tooWide = vectors && Math.max(box.north - box.south, box.east - box.west) > 0.1;
  const square = useMemo(() => squareArea(box), [box]); // what comes is always a square
  const side = sideMetres(square);
  const size = sizeOf(side, lang);
  const sideNow = Math.round(side / ((40075016.686 * Math.cos((((box.south + box.north) / 2) * Math.PI) / 180)) / (256 * 2 ** used)));

  const find = async () => {
    if (query.trim().length < 3 || searching) return;
    setSearching(true);
    setError("");
    try {
      setPlaces((await feature<{ places: Place[] }>("find_address", { query })).places);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setSearching(false);
    }
  };
  const go = (p: Place) => {
    setPlace(p.display_name.split(",")[0]);
    setBox(boxAround(+p.lat, +p.lon, Math.min(Math.max(side, 1000), 8000)));
    setFocus((f) => f + 1);
  };
  const extract = async () => {
    const id = crypto.randomUUID();
    setTask({ id });
    setError("");
    setData(undefined);
    const timer = window.setInterval(() => api.task(id).then((state) => setTask((x) => (x?.id === id ? { id, state } : x)), () => {}), 400);
    try {
      const made = await featureTask<Result>(id, "extract_area", {
        ...square,
        zoom: used,
        land,
        vectors,
        fallback: mirror,
        elevation,
        imagery,
        elevation_fallbacks: elevationReserve,
        imagery_fallbacks: imageryReserve,
        imagery_detail: src.imagery_detail,
        forest_spacing: vectors ? forest : 0,
        ...(vectors ? { buildings: src.buildings, vector_sources: vectorSources, photo_trees: photoTrees && aerial, bare_ground: bareGround } : {}),
      });
      setData(made);
      setShow("photo");
      log("info", `${T("areaReady")}: ${size.sides} · ${made.min_m.toFixed(0)}–${made.max_m.toFixed(0)} m`);
    } catch (e) {
      if (e instanceof ApiError && e.data.cancelled) log("info", T("areaCancelled"));
      else {
        setError((e as Error).message);
        log("error", (e as Error).message);
      }
    } finally {
      window.clearInterval(timer);
      setTask(null);
    }
  };
  const answered = data?.metadata?.sources?.vectors;
  const failed = [...new Set(data?.metadata?.vector_failures?.map((f) => f.source))].filter((s) => s !== answered);
  const replaced = (["elevation", "imagery"] as const).flatMap((kind) => {
    const failures = data?.metadata?.[`${kind}_failures`];
    const used = data?.metadata?.sources?.[kind];
    return failures?.length && used ? [{ kind, failures, used }] : [];
  });
  const lines = creditLines([data?.metadata && JSON.stringify(data.metadata)]);
  const option = (s: Source) => (
    <option key={s.id} value={s.id} disabled={!usable(s)}>
      {label(s.id)}
      {s.custom ? ` · ${T("ownSource")}` : ""}
      {REGION[s.id] ? ` · ${T(REGION[s.id])}` : ""}
      {!s.possible ? ` · ${T("notHere")}` : s.needs_key && !s.key_saved ? ` · ${T("needsKeyYL")}` : ""}
    </option>
  );
  const state = task?.state;
  const room = graph.nodes.length + 3 <= 64;
  const name = place || T("realMap");
  return (
    <div className="yl-map-area" data-map-area>
      <section className="yl-map-side yl-props" aria-label={T("placePanel")}>
        <h4>
          <Search size={14} />
          {T("placePanel")}
        </h4>
        <form
          className="yl-find"
          onSubmit={(e) => {
            e.preventDefault();
            void find();
          }}
        >
          <input data-address aria-label={T("address")} placeholder={T("address")} value={query} onChange={(e) => setQuery(e.target.value)} />
          <button type="submit" data-find title={T("findPlace")} aria-label={T("findPlace")} disabled={searching || query.trim().length < 3}>
            {searching ? <Spinner /> : <Search size={14} />}
          </button>
        </form>
        {places && (
          <ul className="yl-places" aria-live="polite">
            {!places.length && <li className="muted">{T("noPlaces")}</li>}
            {places.map((p) => (
              <li key={p.display_name}>
                <button type="button" data-place onClick={() => go(p)}>
                  {p.display_name}
                </button>
              </li>
            ))}
          </ul>
        )}
        <small>
          <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
            © OpenStreetMap contributors
          </a>
        </small>
        <h4>{T("areaBox")}</h4>
        <label>
          {T("areaSide")}
          <input
            type="number"
            data-area-side
            min={100}
            max={200000}
            step={100}
            value={Math.round(side)}
            onChange={(e) => +e.target.value >= 100 && +e.target.value <= 200000 && setBox(boxAround((box.south + box.north) / 2, (box.west + box.east) / 2, +e.target.value))}
          />
        </label>
        <p className="yl-area-size" data-area-size>
          <strong>{size.area}</strong> · {size.sides}
        </p>
        <small>
          {T("areaSquare")}{" "}
          <a href={T("areaSizesLink")} target="_blank" rel="noreferrer" data-area-sizes>
            {T("areaSizes")}
          </a>
        </small>
        <details className="yl-params">
          <summary>{T("coordinates")}</summary>
          {(["north", "south", "west", "east"] as const).map((k) => (
            <label key={k}>
              {T(k)}
              <input type="number" data-bound={k} step={0.001} value={+box[k].toFixed(6)} onChange={(e) => e.target.value !== "" && setBox({ ...box, [k]: +e.target.value })} />
            </label>
          ))}
        </details>
        <small>{T("areaKeys")}</small>
        {large && <DownloadSpeed lang={lang} speed={speed} onSpeed={setSpeed} disabled={bringing} />}
      </section>

      <section className="yl-map-main">
        <div className="yl-map-view">
          <div className="yl-map-layer" hidden={show !== "map"}>
            <WorldMap box={square} onBox={setBox} lang={lang} focus={focus} />
          </div>
          {data && show === "3d" && <Landscape data={data} colour={data.texture ?? data.albedo} view={view} lang={lang} widthM={side} zoom={100} grid spin={false} onStage={() => {}} />}
          {data && show === "photo" && (
            <div className="yl-area-photo">
              <div style={{ aspectRatio: `${data.metadata!.width}/${data.metadata!.height}` }}>
                <img src={imageUrl(data.texture!)} alt={T("areaPhoto")} draggable={false} />
                {overlay && data.city && <CityOverlay city={data.city} />}
              </div>
            </div>
          )}
          {data && show !== "map" && lines.length > 0 && (
            <div className="yl-credits">
              {lines.map((s) => (
                <div key={s}>{s}</div>
              ))}
            </div>
          )}
          {data && (
            <div className="yl-hud tl">
              {(["map", "photo", "3d"] as const).map((k) => (
                <button type="button" key={k} data-area-view={k} aria-pressed={show === k} onClick={() => setShow(k)}>
                  {T(`area_${k}`)}
                </button>
              ))}
            </div>
          )}
        </div>
        <div className="yl-map-bar">
          <div className="yl-map-info" aria-live="polite">
            {large ? (
              <span>{T("regionHint")}</span>
            ) : running ? (
              <>
                <strong>{state?.stage ? T(`stage_${state.stage}` as StringKey) : T("areaStarting")}{state?.total ? ` · ${state.done}/${state.total}` : ""}</strong>
                {state && <Checklist items={state.checklist} lang={lang} />}
              </>
            ) : error ? (
              <span role="alert" data-map-error>
                {error}
              </span>
            ) : data ? (
              <strong data-area-ready>
                {size.sides} · {size.area} · {data.min_m.toFixed(0)} – {data.max_m.toFixed(0)} m · {data.metadata!.width} × {data.metadata!.height}
              </strong>
            ) : (
              <span className={tooFine || tooWide ? "warn" : ""}>{tooWide ? T("areaVectorLimit") : tooFine ? T("areaTooFine") : `${size.sides} · ${size.area} · ${T("reliefGrid")} ≈ ${sideNow} × ${sideNow} · ${(side / sideNow).toFixed(1)} m/px`}</span>
            )}
          </div>
          {large ? null : task ? (
            <button type="button" data-cancel-area onClick={() => void api.cancelTask(task.id).catch(() => {})}>
              {T("cancel")}
            </button>
          ) : (
            <button type="button" className={data ? "" : "primary"} data-extract disabled={tooFine || tooWide} onClick={() => void extract()}>
              <Download size={14} /> {T(data ? "getAgain" : "getArea")}
            </button>
          )}
          {data && !running && !large && (
            <>
              <button type="button" data-use-area="project" className="primary" onClick={() => onUse("project", areaGraph(data, place), name)}>
                {T("useNewProject")}
              </button>
              <button type="button" data-use-area="add" disabled={!room} title={room ? undefined : T("limitExtensionYL")} onClick={() => onUse("add", areaGraph(data, place), name)}>
                {T("useAdd")}
              </button>
              <button type="button" data-use-area="replace" onClick={() => onUse("replace", areaGraph(data, place), name)}>
                {T("useReplace")}
              </button>
            </>
          )}
        </div>
      </section>

      <section className="yl-map-side yl-props" aria-label={T("sourcesPanel")}>
        <Segmented
          name="map-mode"
          value={mode}
          onChange={(m) => !running && setMode(m)}
          options={[
            { value: "area", label: T("modeArea") },
            { value: "region", label: T("modeRegion") },
          ]}
        />
        {data && !large && (
          <div className="yl-area-result" data-area-result>
            <h4>
              <Box size={14} />
              {T("areaReady")}
            </h4>
            {data.city && (
              <>
                <small data-city-count>
                  {data.city.buildings.filter((b) => b.render).length} {T("cityBuildingsYL")} · {data.city.roads.length} {T("cityRoadsYL")} · {data.city.vegetation.instances.length} {T("cityTreesYL")}
                  {!!data.city.vegetation.generated && ` · ${data.city.vegetation.generated} ${T("generatedYL")}`}
                  {data.city.vegetation.limited && ` · ${T("forestLimitYL")}`}
                </small>
                {!!data.city.skipped && (
                  <small>
                    {T("citySkippedYL")} {data.city.skipped}
                  </small>
                )}
                <label>
                  {T("cityOverlayYL")}
                  <input type="checkbox" data-city-toggle checked={overlay} onChange={(e) => setOverlay(e.target.checked)} />
                </label>
              </>
            )}
            {replaced.map(({ kind, failures, used }) => (
              <small key={kind} role="status" data-fell-back={kind} title={failures.map((f) => `${label(f.source)}: ${f.error}`).join("\n")}>
                {T(kind === "elevation" ? "elevationSourceYL" : "imagerySourceYL")} · {failures.map((f) => label(f.source)).join(", ")}: {T("vectorFellBackYL")} {label(used)}.{used === "copernicus" && " " + T("fellBackSurface")}
              </small>
            ))}
            {answered && failed.length > 0 && (
              <small role="status" data-vector-fallback>
                {failed.map((s) => VECTOR_SOURCES[s]).join(", ")}: {T("vectorFellBackYL")} {VECTOR_SOURCES[answered]}.{answered === "overture" && " " + T("vectorNoLanesYL")}
              </small>
            )}
            {data.metadata?.relief_check?.differs && (
              <small role="alert" className="warn" data-relief-differs>
                {T("reliefDiffers")} {T("reliefTop")}: {data.metadata.relief_check.top_m.toFixed(0)} m · Terrarium {data.metadata.relief_check.reference_top_m.toFixed(0)} m. {T("reliefSlope")}: {data.metadata.relief_check.slope_deg.toFixed(1)}° · Terrarium {data.metadata.relief_check.reference_slope_deg.toFixed(1)}°.
              </small>
            )}
            {!!data.metadata?.bare_ground?.lowered_max_m && (
              <small role="status" data-bare-ground-done>
                {T("bareGroundDone")} {data.metadata.bare_ground.lowered_max_m.toFixed(0)} m.
              </small>
            )}
            {data.metadata?.land && <LandShares land={data.metadata.land} lang={lang} />}
            <Gaps gaps={data.metadata?.map_gaps} lang={lang} />
            {data.metadata?.land_unavailable && <small role="status">{T("landUnavailable")} {data.metadata.land_unavailable}</small>}
            {data.metadata?.bare_ground?.unavailable && <small role="status">{T("bareGroundUnknown")}</small>}
            {data.metadata?.vectors_unavailable && <small role="alert">{T("osmFailed")}</small>}
            <div className="yl-downloads">
              {data.bundle && (
                <a download="YmirLand.zip" href={"data:application/zip;base64," + data.bundle}>
                  {T("textureYL")} + DEM + JSON · ZIP
                </a>
              )}
              <a download="YmirLand.png" href={imageUrl(data.png)}>
                PNG · 16 bit
              </a>
              {data.texture && (
                <a download={data.texture.startsWith("/9j/") ? "surface.jpg" : "surface.png"} href={imageUrl(data.texture)}>
                  {T("textureSave")}
                </a>
              )}
              <a download="YmirLand.json" href={jsonUrl(data.metadata)}>
                {T("metadataYL")}
              </a>
              {data.city && (
                <a data-city download="city.json" href={jsonUrl(data.city)}>
                  city.json · ODbL
                </a>
              )}
              {data.vectors != null && (
                <a download="OSM.json" href={jsonUrl(data.vectors)}>
                  OSM JSON
                </a>
              )}
            </div>
          </div>
        )}
        <h4>
          <MapIcon size={14} />
          {T("sourcesPanel")}
        </h4>
        <fieldset disabled={running}>
          <label>
            {T("elevationSourceYL")}
            <select
              data-elevation
              value={elevation}
              onChange={(e) => {
                setPrefs({ elevationFallbacks: afterMain(elevationFallbacks, elevation, e.target.value) });
                change({ elevation: e.target.value });
              }}
            >
              {(sources?.elevation ?? []).map(option)}
            </select>
          </label>
          {!large && <Reserve kind="elevation" order={[elevation, ...elevationReserve]} all={(sources?.elevation ?? []).filter(usable)} name={label} lang={lang} onChange={(ids) => reserve({ elevationFallbacks: ids })} />}
          {!large && <label title={T("tileZoomHelp")}>
            {T("tileZoom")}
            <select data-tile-zoom value={zoom} onChange={(e) => {
              setZoom(+e.target.value);
              setData(undefined);
              setShow("map");
            }}>
              <option value={0}>
                {T("automatic")} · {auto}
              </option>
              {Array.from({ length: maxZoom }, (_, i) => maxZoom - i).map((z) => (
                <option key={z} value={z} disabled={tilesAt(box, z) > MAX_TILES}>
                  {z}
                </option>
              ))}
            </select>
          </label>}
          <label>
            {T("imagerySourceYL")}
            <select
              data-imagery
              value={imagery}
              onChange={(e) => {
                setPrefs({ imageryFallbacks: afterMain(imageryFallbacks, imagery, e.target.value) });
                change({ imagery: e.target.value });
              }}
            >
              {(sources?.imagery ?? []).map(option)}
            </select>
          </label>
          {!large && <Reserve kind="imagery" order={[imagery, ...imageryReserve]} all={(sources?.imagery ?? []).filter(usable)} name={label} lang={lang} onChange={(ids) => reserve({ imageryFallbacks: ids })} />}
          {imagery === "geosampa" && <small data-licence>{T("shareAlike")}</small>}
          <label>
            {T("imageryDetailYL")}
            <select data-imagery-detail value={src.imagery_detail} onChange={(e) => change({ imagery_detail: +e.target.value })}>
              {[0, 1, 2, 3].map((d) => (
                <option key={d} value={d}>
                  ×{2 ** d}
                </option>
              ))}
            </select>
          </label>
          <button type="button" className="yl-own-open" data-own-sources onClick={() => setOwn(true)}>
            <Layers size={13} /> {T("ownSources")}…
          </button>
          {!large && (
            <label title={T("landClassesHelp")}>
              {T("landClasses")}
              <input
                type="checkbox"
                data-land
                checked={land}
                onChange={(e) => {
                  setLand(e.target.checked);
                  setData(undefined);
                  setShow("map");
                }}
              />
            </label>
          )}
          {!large && <small>{T("landClassesHelp")}</small>}
          {!large && <h4>{T("vectorsYL")}</h4>}
          {!large && <label>
            {T("includeVectors")}
            <input
              type="checkbox"
              data-vectors
              checked={vectors}
              onChange={(e) => {
                setVectors(e.target.checked);
                setData(undefined);
                setShow("map");
              }}
            />
          </label>}
          {vectors && !large && (
            <>
              {[...vectorSources, ""].map((id, slot) => {
                const choices = vectorChoices(vectorSources, slot);
                return (
                  !!choices.length && (
                    <label key={slot} title={T("vectorSourceHintYL")}>
                      {T(slot ? "vectorFallbackYL" : "vectorSourceYL")}
                      <select
                        data-vector-source={slot}
                        value={id}
                        onChange={(e) => {
                          setPrefs({ vectorSources: chooseVector(vectorSources, slot, e.target.value as VectorSource | "") });
                          setData(undefined);
                          setShow("map");
                        }}
                      >
                        {!!slot && <option value="">{T("vectorNoFallbackYL")}</option>}
                        {choices.map((c) => (
                          <option key={c} value={c}>
                            {VECTOR_SOURCES[c]}
                          </option>
                        ))}
                      </select>
                    </label>
                  )
                );
              })}
              {vectorSources.includes("osm") && (
                <>
                  <label title={T("buildingsSourceHintYL")}>
                    {T("buildingsSourceYL")}
                    <select data-buildings value={src.buildings} onChange={(e) => change({ buildings: e.target.value })}>
                      <option value="osm">OpenStreetMap</option>
                      <option value="osm+overture">OpenStreetMap + Overture</option>
                    </select>
                  </label>
                  <label title={T("overpassMirrorHintYL")}>
                    private.coffee
                    <input type="checkbox" checked={mirror} onChange={(e) => setMirror(e.target.checked)} />
                  </label>
                </>
              )}
              <label>
                {T("forestSpacingYL")}
                <select data-forest value={forest} onChange={(e) => setForest(Number(e.target.value))}>
                  <option value={0}>{T("disabled")}</option>
                  {[8, 12, 20, 30].map((m) => (
                    <option key={m} value={m}>
                      {m} m
                    </option>
                  ))}
                </select>
              </label>
              <label title={T("photoTreesHelp")}>
                {T("photoTrees")}
                <input type="checkbox" data-photo-trees disabled={!aerial} checked={photoTrees && aerial} onChange={(e) => setPhotoTrees(e.target.checked)} />
              </label>
              <small>{T("photoTreesHelp")}</small>
              <label title={T("bareGroundHelp")}>
                {T("bareGround")}
                <input type="checkbox" data-bare-ground checked={bareGround} onChange={(e) => setBareGround(e.target.checked)} />
              </label>
              <small>{T("bareGroundHelp")}</small>
              {(vectorSources.includes("overture") || src.buildings === "osm+overture") && (
                <small>
                  <a href="https://docs.overturemaps.org/attribution/" target="_blank" rel="noreferrer">
                    © Overture Maps Foundation
                  </a>
                </small>
              )}
            </>
          )}
        </fieldset>
        {large && <LargeRegion lang={lang} box={box} place={place} elevation={elevation} imagery={imagery} detail={src.imagery_detail} speed={speed} onRunning={setBringing} onUse={(made, called) => onUse("project", areaGraph(made, called), called)} log={log} />}
      </section>
      {own && (
        <OwnSources
          lang={lang}
          box={box}
          onClose={() => setOwn(false)}
          onChanged={(added) => {
            setOwnRev((v) => v + 1);
            if (added) change({ [added.kind]: added.id });
          }}
        />
      )}
    </div>
  );
}
