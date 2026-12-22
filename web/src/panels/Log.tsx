// Log panel: what happened, newest first, filtered by level. Errors and warnings feed the status-bar counters; a line
// about an item selects it. Replaces AskrGarden's "Problems" with a general-purpose list.
import { CircleCheck, Eraser } from "lucide-react";
import { useState } from "react";
import { LevelIcon } from "../components/Shell";
import { t } from "../i18n";
import type { Lang, LogEntry } from "../types";
import { IconBtn, Segmented } from "../ui";

export default function Log({ lang, entries, onPick, onClear }: { lang: Lang; entries: LogEntry[]; onPick: (item: string) => void; onClear: () => void }) {
  const [level, setLevel] = useState<"all" | "warn" | "error">("all");
  const shown = entries.filter((e) => level === "all" || e.level === level || (level === "warn" && e.level === "error")).slice().reverse();
  return (
    <div className="log" data-log>
      <div className="panel-bar">
        <Segmented
          name="log-level"
          value={level}
          onChange={setLevel}
          options={[
            { value: "all", label: t(lang, "logAll") },
            { value: "warn", label: t(lang, "warnings") },
            { value: "error", label: t(lang, "errors") },
          ]}
        />
        <span className="spacer" />
        <IconBtn label={t(lang, "logClear")} onClick={onClear} disabled={!entries.length} data-log="clear">
          <Eraser size={14} />
        </IconBtn>
      </div>
      {shown.length === 0 ? (
        <div className="empty-state">
          <CircleCheck size={22} />
          <p className="muted">{t(lang, "logEmpty")}</p>
        </div>
      ) : (
        <div className="log-list">
          {shown.map((e) => (
            <button type="button" key={e.id} className={`log-line ${e.level}`} onClick={() => e.item && onPick(e.item)} data-log-level={e.level}>
              <LevelIcon level={e.level} />
              <time>{new Date(e.at).toLocaleTimeString(lang === "pt" ? "pt-BR" : "en")}</time>
              <span>{e.text}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
