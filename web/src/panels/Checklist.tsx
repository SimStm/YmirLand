// Every stage of a long job from the start, each with its state, its count, its time and its error (tasks.py).
import { Ban, Check, Circle, CircleX } from "lucide-react";
import type { Check as Item } from "../api";
import { t, type StringKey } from "../i18n";
import type { Lang } from "../types";
import { Spinner } from "../ui";

const ICON = { waiting: <Circle size={14} />, running: <Spinner />, done: <Check size={14} />, failed: <CircleX size={14} />, skipped: <Ban size={14} /> };
export const clock = (s: number) => (s < 60 ? `${Math.round(s)} s` : s < 3600 ? `${Math.floor(s / 60)} min ${Math.round(s % 60)} s` : `${Math.floor(s / 3600)} h ${Math.round((s % 3600) / 60)} min`);

export function Checklist({ items, lang }: { items: Item[]; lang: Lang }) {
  return (
    <ol className="yl-checklist" data-checklist aria-live="off">
      {items.map((c) => (
        <li key={c.stage} data-stage={c.stage} data-state={c.state}>
          <span title={t(lang, `check_${c.state}`)} aria-label={t(lang, `check_${c.state}`)}>
            {ICON[c.state]}
          </span>
          <b>{t(lang, `stage_${c.stage}` as StringKey)}</b>
          <span>
            {c.total > 0 && c.state !== "skipped" && `${c.done} / ${c.total}`}
            {c.seconds >= 1 && ` · ${clock(c.seconds)}`}
          </span>
          {c.state === "running" && c.total > 1 && <progress max={c.total} value={c.done} />}
          {c.error && <small role="alert">{c.error}</small>}
        </li>
      ))}
    </ol>
  );
}
