// The named settings of the newer nodes, drawn from the core's own list (ymirland/node_settings.json), and the buttons
// that read the maps a simulation leaves.
import { ChevronDown } from "lucide-react";
import { nodeSettings, taps, type SettingRule } from "../items";
import { t, type StringKey } from "../i18n";
import { append, type Block } from "../terrainGraph";
import { useRamps } from "../ramps";
import type { Lang } from "../types";
import { rampCss } from "../viewport";
import { Check, Slider } from "./fields";
import type { GraphProps } from "./Graph";

const WIDE: Record<string, string> = { facing: "°", spread: "°", sun: "°", windFrom: "°", towards: "°", dip: "°", tilt: "°" };

export function NodeSettings({ node, lang, patch }: { node: Block; lang: Lang; patch: (update: Partial<Block>) => void }) {
  const rules = nodeSettings[node.op];
  if (!rules) return null;
  const T = (k: string) => t(lang, k as StringKey);
  const put = (name: string, value: number | string) => {
    const next = { ...node.set, [name]: value };
    if (value === rules[name].default) delete next[name];
    patch({ set: Object.keys(next).length ? next : undefined });
  };
  const field = ([name, rule]: [string, SettingRule]) => {
    const value = node.set?.[name] ?? rule.default;
    const label = T(`set_${name}`);
    if (name === "ramp") return <RampPicker key={name} value={String(value)} lang={lang} onChange={(v) => put(name, v)} />;
    // A connected mask drives the ramp by itself.
    if (name === "drive" && node.mask !== undefined) return <small key={name}>{T("driveMask")}</small>;
    // The altitude and slope of a layer need the height port.
    if (node.op === "layerYL" && name !== "blend" && node.c === undefined) return name === "altLow" ? <small key={name}>{T("layerNeedsHeight")}</small> : null;
    if (node.op === "talusYL" && name === "angle" && !["scree", "repose"].includes(String(node.set?.style))) return null;
    if (node.op === "iceCutYL" && name === "line" && node.set?.style === "sheet") return null;
    if (node.op === "levelsYL" && node.set?.auto && (name === "inLow" || name === "inHigh")) return null;
    if (rule.choices)
      return (
        <label key={name}>
          {label}
          <select data-set={name} value={value} onChange={(e) => put(name, e.target.value)}>
            {rule.choices.map((c) => (
              <option key={c} value={c}>
                {T(`pick_${c}`)}
              </option>
            ))}
          </select>
        </label>
      );
    if (rule.min === 0 && rule.max === 1) return <Check key={name} label={label} checked={!!value} data-set={name} onChange={(v) => put(name, +v)} />;
    return <Slider key={name} label={label} unit={WIDE[name]} min={rule.min} max={rule.max} value={+value} initial={+rule.default} resetLabel={T("resetValue")} onChange={(v) => put(name, v)} />;
  };
  return (
    <div className="yl-settings" data-settings={node.op}>
      {Object.entries(rules).map(field)}
    </div>
  );
}

function RampPicker({ value, lang, onChange }: { value: string; lang: Lang; onChange: (id: string) => void }) {
  const set = useRamps();
  const chosen = set?.ramps.find((r) => r.id === value);
  const groups = [...new Set(set?.ramps.map((r) => r.group))];
  return (
    <details className="yl-ramps">
      <summary data-ramp-open>
        <span>{chosen?.name[lang] ?? value}</span>
        <ChevronDown size={13} />
        <i style={{ background: chosen && rampCss(chosen) }} />
      </summary>
      {groups.map((g) => (
        <div key={g}>
          <small>{t(lang, `ramp_${g}` as StringKey)}</small>
          {set!.ramps
            .filter((r) => r.group === g)
            .map((r) => (
              <button type="button" key={r.id} data-ramp={r.id} aria-pressed={r.id === value} title={r.name[lang]} onClick={() => onChange(r.id)}>
                <i style={{ background: rampCss(r) }} />
                <span>{r.name[lang]}</span>
              </button>
            ))}
        </div>
      ))}
      <small>{set?.credit}</small>
    </details>
  );
}

/** One button per map the simulation leaves; each adds a mask node that reads it. */
export function Taps({ graph, change, lang }: GraphProps) {
  const at = graph.output;
  const maps = taps[graph.nodes[at].op];
  if (!maps) return null;
  return (
    <>
      <h4>{t(lang, "tapsTitle")}</h4>
      <div className="yl-presets" data-taps>
        {maps.map((map) => {
          const made = graph.nodes.findIndex((n) => n.op === "tapYL" && n.a === at && (n.set?.map ?? "flow") === map);
          return (
            <button
              type="button"
              key={map}
              data-tap={map}
              disabled={made < 0 && graph.nodes.length >= 64}
              onClick={() => change(made < 0 ? append(graph, "tapYL", { a: at, set: map === "flow" ? undefined : { map } }) : { ...graph, output: made })}
            >
              {made < 0 ? "+ " : ""}
              {t(lang, `pick_${map}` as StringKey)}
            </button>
          );
        })}
      </div>
    </>
  );
}
