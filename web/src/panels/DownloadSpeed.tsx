// How hard a large region asks its servers: pieces at the same time, and times each piece is asked for.
import { useEffect, useState } from "react";
import { t, type StringKey } from "../i18n";
import type { Lang } from "../types";

export type Speed = { at_once: number; tries: number };
/** The defaults and the most of the server. */
const USUAL: Speed = { at_once: 5, tries: 3 };
const MOST: Speed = { at_once: 50, tries: 20 };
const FIELDS = { at_once: "regionAtOnce", tries: "regionTries" } as const satisfies Record<keyof Speed, StringKey>;
const STORE = "ymirland.download";

const fits = (k: keyof Speed, v: unknown): v is number => Number.isInteger(v) && (v as number) >= 1 && (v as number) <= MOST[k];

function stored(): Speed {
  try {
    const s = JSON.parse(localStorage.getItem(STORE) ?? "{}");
    return { at_once: fits("at_once", s.at_once) ? s.at_once : USUAL.at_once, tries: fits("tries", s.tries) ? s.tries : USUAL.tries };
  } catch {
    return USUAL;
  }
}

/** The choice of the person, kept for the next time. */
export function useSpeed() {
  const [speed, setSpeed] = useState(stored);
  useEffect(() => {
    try {
      localStorage.setItem(STORE, JSON.stringify(speed));
    } catch {
      /* optional */
    }
  }, [speed]);
  return [speed, setSpeed] as const;
}

export function DownloadSpeed({ lang, speed, onSpeed, disabled }: { lang: Lang; speed: Speed; onSpeed: (s: Speed) => void; disabled: boolean }) {
  const T = (k: StringKey) => t(lang, k);
  const keys = Object.keys(FIELDS) as (keyof Speed)[];
  return (
    <fieldset data-speed disabled={disabled}>
      <h4>{T("regionSpeed")}</h4>
      {keys.map((k) => (
        <label key={k}>
          {T(FIELDS[k])}
          <input type="number" data-speed-field={k} min={1} max={MOST[k]} step={1} value={speed[k]} onChange={(e) => fits(k, +e.target.value) && onSpeed({ ...speed, [k]: +e.target.value })} />
        </label>
      ))}
      <small className={keys.some((k) => speed[k] > USUAL[k]) ? "warn" : ""} data-speed-warning>
        {T("regionSpeedWarn")}
      </small>
      {keys.some((k) => speed[k] !== USUAL[k]) && (
        <button type="button" data-speed-reset onClick={() => onSpeed(USUAL)}>
          {T("regionSpeedReset")}
        </button>
      )}
    </fieldset>
  );
}
