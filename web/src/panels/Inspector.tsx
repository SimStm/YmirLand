// Properties panel: the fields of the selected item in collapsible groups, each field with an ⓘ help card. Shows the
// standard controls (text, segmented, colour chips, slider + number, switch, textarea) and Zod validation: a bad value
// shows its message under the field and is not applied.
import { ChevronDown, ChevronRight, Copy, MousePointerClick, Trash2 } from "lucide-react";
import { useEffect, useState, type ReactNode } from "react";
import { t, type StringKey } from "../i18n";
import { COLORS, ItemSchema, KINDS, type Item } from "../items";
import type { Prefs } from "../prefs";
import type { Lang } from "../types";
import { IconBtn, Info, Segmented, Toggle } from "../ui";
import { KindIcon } from "./common";

export interface InspectorProps {
  lang: Lang;
  items: Item[];
  selection: string[];
  prefs: Prefs["inspector"];
  onPrefs: (patch: Partial<Prefs["inspector"]>) => void;
  onChange: (id: string, patch: Partial<Omit<Item, "id">>, mergeKey?: string) => void;
  onDuplicate: (ids: string[]) => void;
  onDelete: (ids: string[]) => void;
}

export default function Inspector(p: InspectorProps) {
  const T = (k: StringKey) => t(p.lang, k);
  const sel = p.items.filter((i) => p.selection.includes(i.id));
  if (!sel.length) {
    return (
      <div className="inspector empty">
        <div className="empty-state">
          <MousePointerClick size={24} />
          <h3>{T("noSelectionTitle")}</h3>
          <p className="muted">{T("noSelection")}</p>
          <ul className="tips">
            <li>{T("tipContext")}</li>
            <li>{T("tipTabs")}</li>
            <li>{T("tipPalette")}</li>
          </ul>
        </div>
      </div>
    );
  }
  if (sel.length > 1) {
    return (
      <div className="inspector">
        <div className="insp-head">
          <div className="insp-title">
            <h2>
              {sel.length} {T("selectedItems")}
            </h2>
          </div>
        </div>
        <div className="row-actions">
          <button type="button" onClick={() => p.onDuplicate(sel.map((i) => i.id))}>
            <Copy size={14} /> {T("duplicate")}
          </button>
          <button type="button" className="danger" onClick={() => p.onDelete(sel.map((i) => i.id))}>
            <Trash2 size={14} /> {T("delete")}
          </button>
        </div>
      </div>
    );
  }
  const it = sel[0];
  const set = (patch: Partial<Omit<Item, "id">>, key?: string) => p.onChange(it.id, patch, key ? `${it.id}.${key}` : undefined);
  const group = (id: string, title: string, body: ReactNode) => {
    const closed = !!p.prefs.closed[id];
    return (
      <section className="pgroup" data-group={id}>
        <h3 onClick={() => p.onPrefs({ closed: { ...p.prefs.closed, [id]: !closed } })}>
          {closed ? <ChevronRight size={13} /> : <ChevronDown size={13} />}
          {title}
        </h3>
        {!closed && body}
      </section>
    );
  };
  const field = (key: string, label: StringKey, help: StringKey, control: ReactNode, error?: string | null) => (
    <div className={`param${error ? " invalid" : ""}`} data-field={key}>
      <span className="param-label">
        {T(label)}
        <Info title={T(label)} label={T("help")}>
          <p>{T(help)}</p>
        </Info>
      </span>
      <div className="param-field">
        {control}
        {error && <div className="field-error">{error}</div>}
        {p.prefs.inlineHelp && <div className="phelp">{T(help)}</div>}
      </div>
    </div>
  );
  return (
    <div className="inspector" data-inspector={it.id}>
      <div className="insp-head">
        <div className="insp-title">
          <h2>
            <KindIcon kind={it.kind} /> {it.name}
          </h2>
          <code>{it.id}</code>
        </div>
        <div className="insp-actions">
          <IconBtn label={T("duplicate")} shortcut="Ctrl+D" onClick={() => p.onDuplicate([it.id])}>
            <Copy size={14} />
          </IconBtn>
          <IconBtn label={T("delete")} shortcut="Del" onClick={() => p.onDelete([it.id])}>
            <Trash2 size={14} />
          </IconBtn>
        </div>
      </div>
      {group(
        "item",
        T("groupItem"),
        <>
          <NameField key={it.id} lang={p.lang} value={it.name} onCommit={(name) => set({ name })} render={(input, error) => field("name", "fieldName", "helpName", input, error)} />
          {field(
            "kind",
            "fieldKind",
            "helpKind",
            <Segmented name="kind" value={it.kind} onChange={(kind) => set({ kind })} options={KINDS.map((k) => ({ value: k, label: T(`kind_${k}`) }))} />,
          )}
          {field("enabled", "fieldEnabled", "helpEnabled", <Toggle checked={it.enabled} onChange={(enabled) => set({ enabled })} data-field-input="enabled" />)}
        </>,
      )}
      {group(
        "look",
        T("groupLook"),
        <>
          {field(
            "color",
            "fieldColor",
            "helpColor",
            <div className="swatches">
              {COLORS.map((c) => (
                <button key={c} type="button" className={`swatch c-${c}${it.color === c ? " on" : ""}`} aria-label={c} data-color={c} onClick={() => set({ color: c })} />
              ))}
            </div>,
          )}
          <SizeField key={it.id} value={it.size} onChange={(size) => set({ size }, "size")} render={(control, error) => field("size", "fieldSize", "helpSize", control, error)} lang={p.lang} />
        </>,
      )}
      {group(
        "notes",
        T("groupNotes"),
        <><textarea className="wide notes" rows={5} value={it.notes} maxLength={2000} onChange={(e) => set({ notes: e.target.value }, "notes")} data-field-input="notes" />
          {it.notes && <div className="yl-markdown" data-note-preview>{it.notes.split("\n").map((line,i)=>{
            const parts=line.replace(/^(#{1,3} |[-*] )/,"").split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((v,k)=>
              v.startsWith("**")?<strong key={k}>{v.slice(2,-2)}</strong>:v.startsWith("`")?<code key={k}>{v.slice(1,-1)}</code>:v);
            return /^#{1,3} /.test(line)?<h4 key={i}>{parts}</h4>:<div key={i}>{/^[-*] /.test(line)?"• ":""}{parts}</div>;
          })}</div>}</>,
      )}
    </div>
  );
}

/** Text committed on Enter or blur; Escape restores. Validated with the item schema. */
function NameField({ lang, value, onCommit, render }: { lang: Lang; value: string; onCommit: (v: string) => void; render: (input: ReactNode, error: string | null) => ReactNode }) {
  const [text, setText] = useState(value);
  useEffect(() => setText(value), [value]);
  const check = ItemSchema.shape.name.safeParse(text);
  const error = check.success ? null : t(lang, "errorName");
  const commit = () => {
    if (check.success && check.data !== value) onCommit(check.data);
  };
  return render(
    <input
      className="wide"
      value={text}
      data-field-input="name"
      onChange={(e) => setText(e.target.value)}
      onBlur={commit}
      onKeyDown={(e) => {
        if (e.key === "Enter") commit();
        if (e.key === "Escape") setText(value);
      }}
    />,
    error,
  );
}

/** Slider + number box; the number box accepts any text and shows the error until it is a valid number. */
function SizeField({ lang, value, onChange, render }: { lang: Lang; value: number; onChange: (v: number) => void; render: (control: ReactNode, error: string | null) => ReactNode }) {
  const [text, setText] = useState(String(value));
  useEffect(() => setText(String(value)), [value]);
  const check = ItemSchema.shape.size.safeParse(Number(text.replace(",", ".")));
  const error = text.trim() === "" || !check.success ? t(lang, "errorSize") : null;
  return render(
    <div className="num">
      <input type="range" min={0} max={100} value={value} onChange={(e) => onChange(+e.target.value)} data-field-input="size-range" />
      <span className={`num-box${error ? " bad" : ""}`}>
        <input
          className="num-text"
          value={text}
          inputMode="decimal"
          data-field-input="size"
          onChange={(e) => {
            setText(e.target.value);
            const n = ItemSchema.shape.size.safeParse(Number(e.target.value.replace(",", ".")));
            if (e.target.value.trim() !== "" && n.success) onChange(n.data);
          }}
          onBlur={() => setText(String(value))}
        />
      </span>
    </div>,
    error,
  );
}
