// The Display card of a view: how the terrain looks on screen. Nothing here changes the terrain or its export.
import { Trash2 } from "lucide-react";
import { useState } from "react";
import { t, type StringKey } from "../i18n";
import { setPrefs, usePrefs } from "../prefs";
import { useRamps } from "../ramps";
import type { Lang } from "../types";
import { Segmented } from "../ui";
import { MASK_COLOURS, rampCss, type MaskColour, type Pose } from "../viewport";
import { Check, Slider } from "./fields";
import type { View } from "./TerrainPanels";

export const CAMERAS: Record<string, Pose> = {
  camPerspective: { offset: [1.41, 1.21, 1.82], pan: [0, 0, 0] },
  camLow: { offset: [0.9, 0.24, 1.35], pan: [0, 0, 0] },
  camFront: { offset: [0, 0.55, 2.35], pan: [0, 0, 0] },
  camTop: { offset: [0, 2.6, 0.001], pan: [0, 0, 0] },
};

/** Vertical % that makes the relief of a wide area readable, or 0 when true scale already is. ``relief``: height over width. */
export const suggested = (relief: number) => {
  const n = relief > 0 ? Math.min(500, Math.round(0.08 / relief / 0.5) * 50) : 0;
  return n >= 200 ? n : 0;
};

export function Display({ lang, view, setView, pose, setPose, flat, relief = 0 }: { lang: Lang; view: View; setView: (v: View) => void; pose: () => Pose | null; setPose: (p: Pose) => void; flat: boolean; relief?: number }) {
  const T = (k: StringKey) => t(lang, k);
  const { cameras } = usePrefs();
  const ramps = useRamps();
  const [name, setName] = useState("");
  const set = (patch: Partial<View>) => setView({ ...view, ...patch });
  const reset = T("resetValue");
  const groups = [...new Set(ramps?.ramps.map((r) => r.group))];
  const chosen = ramps?.ramps.find((r) => r.id === view.palette);
  const style = view.style;
  const lit = style !== "data";
  return (
    <div className="yl-props yl-display" data-display>
      {!flat && (
        <>
          <Segmented
            name="style"
            value={style}
            onChange={(v) => set({ style: v })}
            options={(["real", "clay", "data", "mesh"] as const).map((v) => ({ value: v as string, label: T(`style_${v}`), title: T(`style_${v}_help`) }))}
          />
          <h4>{T("displayColours")}</h4>
        </>
      )}
      <label title={T("paletteHelp")}>
        {T("palette")}
        <select data-palette value={view.palette} onChange={(e) => set({ palette: e.target.value })}>
          <option value="natural">{T("paletteNatural")}</option>
          <option value="export">{T("paletteExport")}</option>
          {groups.map((g) => (
            <optgroup key={g} label={T(`ramp_${g}` as StringKey)}>
              {ramps!.ramps.filter((r) => r.group === g).map((r) => (
                <option key={r.id} value={r.id}>
                  {r.name[lang]}
                </option>
              ))}
            </optgroup>
          ))}
        </select>
      </label>
      {chosen && <div className="yl-ramp" style={{ background: rampCss(chosen) }} />}
      <small>{T("paletteHelp")}</small>
      {flat && (
        <label>
          {T("flatHeight")}
          <select data-flat-height value={view.flatHeight} onChange={(e) => set({ flatHeight: e.target.value })}>
            {(["colour", "shade", "height"] as const).map((k) => (
              <option key={k} value={k}>
                {T(`flat_${k}`)}
              </option>
            ))}
          </select>
        </label>
      )}
      <label>
        {T("maskColours")}
        <select data-mask-colours value={view.maskColour} onChange={(e) => set({ maskColour: e.target.value })}>
          {(Object.keys(MASK_COLOURS) as MaskColour[]).map((k) => (
            <option key={k} value={k}>
              {T(`mask_${k}`)}
            </option>
          ))}
        </select>
      </label>
      <Check label={T("drape")} title={T("drapeHelp")} checked={view.drape} onChange={(drape) => set({ drape })} data-drape />
      {!flat && (
        <>
          <h4>{T("lightSky")}</h4>
          <Segmented
            name="sky"
            value={view.sky}
            onChange={(sky) => set({ sky })}
            options={(["studio", "day"] as const).map((v) => ({ value: v as string, label: T(`sky_${v}`) }))}
          />
          {lit && (
            <>
              <Slider label={T("lightYL")} unit="°" max={360} value={view.light} initial={315} resetLabel={reset} onChange={(light) => set({ light })} />
              <Slider label={T("angleYL")} unit="°" min={1} max={90} value={view.angle} initial={42} resetLabel={reset} onChange={(angle) => set({ angle })} />
              <Slider label={T("sunPower")} unit="%" max={300} value={view.sunPower} initial={100} resetLabel={reset} onChange={(sunPower) => set({ sunPower })} />
              <Slider label={T("ambientLight")} unit="%" max={300} value={view.ambient} initial={100} resetLabel={reset} onChange={(ambient) => set({ ambient })} />
              <Slider label={T("exposure")} unit="%" min={10} max={300} value={view.exposure} initial={100} resetLabel={reset} onChange={(exposure) => set({ exposure })} />
              <Slider label={T("mistYL")} value={view.mist} initial={0} resetLabel={reset} onChange={(mist) => set({ mist })} />
              <Slider label={T("bounceLight")} unit="%" max={300} value={view.bounce ?? 100} initial={100} resetLabel={reset} onChange={(bounce) => set({ bounce })} />
              <Slider label={T("valleyFog")} value={view.valleyFog ?? 0} initial={0} resetLabel={reset} onChange={(valleyFog) => set({ valleyFog })} />
              {!!view.valleyFog && (
                <>
                  <Slider label={T("fogTop")} unit="%" value={view.fogTop ?? 30} initial={30} resetLabel={reset} onChange={(fogTop) => set({ fogTop })} />
                  <Slider label={T("fogRays")} unit="%" value={view.fogRays ?? 70} initial={70} resetLabel={reset} onChange={(fogRays) => set({ fogRays })} />
                </>
              )}
              <Check label={T("shadowYL")} checked={view.shadows} onChange={(shadows) => set({ shadows })} data-shadows />
              <Check label={T("fullLightingYL")} checked={view.fullLighting ?? true} onChange={(fullLighting) => set({ fullLighting })} data-lighting />
              {(view.fullLighting ?? true) && (
                <Slider label={T("skyOcclusionYL")} unit="%" value={view.skyOcclusion ?? 75} initial={75} resetLabel={reset} onChange={(skyOcclusion) => set({ skyOcclusion })} />
              )}
            </>
          )}
          <h4>{T("reliefDisplay")}</h4>
          <Slider label={T("shadeYL")} unit="%" min={10} max={1000} value={view.vertical} initial={100} resetLabel={reset} onChange={(vertical) => set({ vertical })} />
          {view.vertical === 100 && suggested(relief) > 0 && (
            <button type="button" data-exaggerate title={T("exaggerateHelp")} onClick={() => set({ vertical: suggested(relief) })}>
              {T("exaggerate").replace("{n}", String(suggested(relief)))}
            </button>
          )}
          <Slider label={T("contourLines")} unit="m" max={500} value={view.contour} initial={0} resetLabel={reset} onChange={(contour) => set({ contour })} />
          <Check label={T("solidBlock")} checked={view.block} onChange={(block) => set({ block })} data-block />
          <Check label={T("wireYL")} checked={view.wire} onChange={(wire) => set({ wire })} data-wire />
          <h4>{T("camera")}</h4>
          <Slider label={T("fieldOfView")} unit="°" min={15} max={90} value={view.fov} initial={38} resetLabel={reset} onChange={(fov) => set({ fov })} />
          <Slider label={T("eyeHeight")} unit="m" min={1} max={200} value={view.eyeHeight ?? 2} initial={2} resetLabel={reset} onChange={(eyeHeight) => set({ eyeHeight })} />
          <div className="yl-presets">
            {Object.entries(CAMERAS).map(([k, p]) => (
              <button type="button" key={k} data-camera={k} onClick={() => setPose(p)}>
                {T(k as StringKey)}
              </button>
            ))}
          </div>
          {cameras.map((c, i) => (
            <div className="yl-saved" key={c.name}>
              <button type="button" data-saved-camera={i} onClick={() => setPose(c)}>
                {c.name}
              </button>
              <button type="button" title={T("delete")} aria-label={`${T("delete")}: ${c.name}`} onClick={() => setPrefs({ cameras: cameras.filter((x) => x !== c) })}>
                <Trash2 size={13} />
              </button>
            </div>
          ))}
          <form
            className="yl-saved"
            onSubmit={(e) => {
              e.preventDefault();
              const p = pose();
              const label = name.trim();
              if (!p || !label) return;
              setPrefs({ cameras: [...cameras.filter((c) => c.name !== label), { name: label, ...p }].slice(-24) });
              setName("");
            }}
          >
            <input data-camera-name maxLength={40} placeholder={T("cameraName")} aria-label={T("cameraName")} value={name} onChange={(e) => setName(e.target.value)} />
            <button type="submit" data-save-camera disabled={!name.trim()}>
              {T("saveCamera")}
            </button>
          </form>
        </>
      )}
      <h4>{T("quality")}</h4>
      <label>
        {T("qualityYL")}
        <select data-quality value={view.samples} onChange={(e) => set({ samples: +e.target.value })}>
          {[65, 129, 257, 513, 1025, 2049, 4097].map((s) => (
            <option key={s} value={s}>
              {s} × {s}
            </option>
          ))}
        </select>
      </label>
      {!flat && (
        <>
          <Check label={T("cameraLodYL")} checked={view.cameraLod ?? false} onChange={(cameraLod) => set({ cameraLod })} data-camera-lod />
          {view.cameraLod && <Slider label={T("lodPixelsYL")} min={1} max={12} value={view.lodPixels ?? 3} onChange={(lodPixels) => set({ lodPixels })} />}
        </>
      )}
    </div>
  );
}
