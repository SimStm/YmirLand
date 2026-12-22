// The user's own map services (list_sources, add_source, test_source, remove_source): tiles or WMS, for imagery or
// elevation. The core checks the address, asks for one tile and keeps the key sealed; this dialog only collects the form.
import { Plus, RefreshCw, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { feature } from "../api";
import { t, type StringKey } from "../i18n";
import type { Bounds } from "../mercator";
import type { Lang } from "../types";
import { Modal, Spinner, confirmBox, toast } from "../ui";
import { imageUrl } from "../viewport";

interface OwnSource {
  id: string;
  name: string;
  kind: "imagery" | "elevation";
  service: "xyz" | "wms";
  url: string;
  layer?: string;
  credit: string;
  max_zoom: number;
  has_key: boolean;
}
type Answer = { status: "ok" | "empty" | "unchecked"; message: string; preview?: string; tile_px?: number; min_m?: number; max_m?: number; sources?: OwnSource[]; id: string };

const EMPTY = { name: "", kind: "imagery", service: "xyz", url: "", layer: "", encoding: "terrarium", format: "", version: "1.3.0", max_zoom: "", key: "", credit: "", rights: false };

export function OwnSources({ lang, box, onClose, onChanged }: { lang: Lang; box: Bounds; onClose: () => void; onChanged: (added?: { id: string; kind: OwnSource["kind"] }) => void }) {
  const T = (k: StringKey) => t(lang, k);
  const [rows, setRows] = useState<OwnSource[] | null>(null);
  const [form, setForm] = useState(EMPTY);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const place = { lat: (box.south + box.north) / 2, lon: (box.west + box.east) / 2 };
  const set = (patch: Partial<typeof EMPTY>) => {
    setForm((f) => ({ ...f, ...patch }));
    setError("");
  };
  useEffect(() => {
    feature<{ sources: OwnSource[] }>("list_sources").then((r) => setRows(r.sources), () => setRows([]));
  }, []);
  const run = async (key: string, work: () => Promise<void>) => {
    setBusy(key);
    setError("");
    setAnswer(null);
    try {
      await work();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy("");
    }
  };
  const wms = form.service === "wms";
  const relief = form.kind === "elevation";
  const keyed = form.url.includes("{key}");
  const ready = !!form.name.trim() && !!form.url.trim() && !!form.credit.trim() && form.rights && (!wms || !!form.layer.trim()) && (!keyed || !!form.key.trim());
  const add = () =>
    run("add", async () => {
      const r = await feature<Answer>("add_source", {
        name: form.name, kind: form.kind, service: form.service, url: form.url, credit: form.credit, rights: form.rights, ...place,
        ...(wms ? { layer: form.layer, version: form.version, ...(form.format ? { format: form.format } : {}) } : relief ? { encoding: form.encoding } : {}),
        ...(keyed ? { key: form.key } : {}),
        ...(form.max_zoom ? { max_zoom: Number(form.max_zoom) } : {}),
      });
      setRows(r.sources ?? []);
      setAnswer(r);
      setForm(EMPTY);
      onChanged({ id: r.id, kind: form.kind as OwnSource["kind"] });
    });
  const remove = async (s: OwnSource) => {
    if (!(await confirmBox({ title: T("ownRemove"), message: `${s.name}. ${T("ownRemoveHelp")}`, ok: T("keyRemove"), cancel: T("cancel"), danger: true }))) return;
    await run(s.id, async () => {
      setRows((await feature<{ sources: OwnSource[] }>("remove_source", { source: s.id })).sources);
      onChanged();
      toast(`${T("ownRemoved")}: ${s.name}`, "ok");
    });
  };
  return (
    <Modal open onClose={onClose} title={T("ownSources")} name="own-sources" wide="lg">
      <div className="yl-own">
        <p className="muted">{T("ownHelp")}</p>
        <ul className="app-list">
          {rows === null && <li className="muted">…</li>}
          {rows?.length === 0 && <li className="muted">{T("ownNone")}</li>}
          {rows?.map((s) => (
            <li key={s.id} data-own={s.id}>
              <strong>{s.name}</strong>
              <span className="muted">
                {T(s.kind === "imagery" ? "imagerySourceYL" : "elevationSourceYL")} · {s.service.toUpperCase()}
                {s.layer ? ` · ${s.layer}` : ""} · {s.credit}
              </span>
              <span className="path-row">
                <button type="button" className="ghost" data-own-test disabled={!!busy} onClick={() => void run(s.id, async () => setAnswer(await feature<Answer>("test_source", { source: s.id, ...place })))}>
                  {busy === s.id ? <Spinner /> : <RefreshCw size={13} />} {T("keyTest")}
                </button>
                <button type="button" className="ghost" data-own-remove disabled={!!busy} onClick={() => void remove(s)}>
                  <Trash2 size={13} /> {T("keyRemove")}
                </button>
              </span>
            </li>
          ))}
        </ul>
        {answer && (
          <div className="yl-own-answer" role="status" data-own-answer={answer.status}>
            {answer.preview && <img src={imageUrl(answer.preview)} alt={T("ownPreview")} />}
            <span>
              <strong>{T(`own_${answer.status}` as StringKey)}</strong>
              {answer.tile_px && ` ${answer.tile_px} px.`}
              {answer.min_m !== undefined && answer.max_m !== undefined && ` ${answer.min_m.toFixed(0)} – ${answer.max_m.toFixed(0)} m.`}
            </span>
          </div>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (ready && !busy) void add();
          }}
        >
          <h4>{T("ownAdd")}</h4>
          <label>
            {T("ownName")}
            <input data-own-name maxLength={60} value={form.name} onChange={(e) => set({ name: e.target.value })} />
          </label>
          <label>
            {T("ownKind")}
            <select data-own-kind value={form.kind} onChange={(e) => set({ kind: e.target.value, format: "" })}>
              <option value="imagery">{T("imagerySourceYL")}</option>
              <option value="elevation">{T("elevationSourceYL")}</option>
            </select>
          </label>
          <label>
            {T("ownService")}
            <select data-own-service value={form.service} onChange={(e) => set({ service: e.target.value })}>
              <option value="xyz">{T("ownXyz")}</option>
              <option value="wms">WMS</option>
            </select>
          </label>
          <label className="wide">
            {T("ownUrl")}
            <input data-own-url type="text" spellCheck={false} autoComplete="off" placeholder={wms ? "https://…/wms" : "https://…/{z}/{x}/{y}.png"} value={form.url} onChange={(e) => set({ url: e.target.value })} />
            <small>{T(wms ? "ownUrlWms" : "ownUrlXyz")}</small>
          </label>
          {keyed && (
            <label className="wide">
              {T("ownKey")}
              <input data-own-key type="password" autoComplete="off" spellCheck={false} value={form.key} onChange={(e) => set({ key: e.target.value })} />
            </label>
          )}
          {wms && (
            <>
              <label>
                {T("ownLayer")}
                <input data-own-layer spellCheck={false} value={form.layer} onChange={(e) => set({ layer: e.target.value })} />
              </label>
              <label>
                {T("ownVersion")}
                <select value={form.version} onChange={(e) => set({ version: e.target.value })}>
                  <option>1.3.0</option>
                  <option>1.1.1</option>
                </select>
              </label>
              <label>
                {T("ownFormat")}
                <select data-own-format value={form.format} onChange={(e) => set({ format: e.target.value })}>
                  {(relief ? ["image/tiff", "image/geotiff"] : ["image/jpeg", "image/png"]).map((f, i) => (
                    <option key={f} value={i ? f : ""}>
                      {f}
                    </option>
                  ))}
                </select>
              </label>
            </>
          )}
          {!wms && relief && (
            <label>
              {T("ownEncoding")}
              <select data-own-encoding value={form.encoding} onChange={(e) => set({ encoding: e.target.value })}>
                <option value="terrarium">Terrarium</option>
                <option value="terrain_rgb">Terrain-RGB</option>
              </select>
            </label>
          )}
          <label>
            {T("ownMaxZoom")}
            <input type="number" min={1} max={22} placeholder={relief ? "14" : "18"} value={form.max_zoom} onChange={(e) => set({ max_zoom: e.target.value })} />
          </label>
          <label className="wide">
            {T("ownCredit")}
            <input data-own-credit maxLength={300} value={form.credit} onChange={(e) => set({ credit: e.target.value })} />
          </label>
          <label className="wide check">
            <input data-own-rights type="checkbox" checked={form.rights} onChange={(e) => set({ rights: e.target.checked })} />
            <span>{T("ownRights")}</span>
          </label>
          {error && (
            <p className="field-error wide" role="alert" data-own-error>
              {error}
            </p>
          )}
          <button type="submit" className="primary" data-own-save disabled={!ready || !!busy}>
            {busy === "add" ? <Spinner /> : <Plus size={13} />} {T("keySave")}
          </button>
        </form>
      </div>
    </Modal>
  );
}
