// Explorer panel: a searchable list with selection (click, Ctrl/Shift+click), drag to reorder (dnd-kit sortable in
// the App's DndContext), double-click to rename and right-click menus for an item and for the empty area. The menus
// come from App (one Command list for menus, palette and keys); this panel only reports what was clicked.
import { useDroppable } from "@dnd-kit/core";
import { SortableContext, useSortable, verticalListSortingStrategy } from "@dnd-kit/sortable";
import { CSS } from "@dnd-kit/utilities";
import { CircleOff, Plus, Search } from "lucide-react";
import { useMemo, useState } from "react";
import { ContextArea, type MenuEntry } from "../components/Shell";
import { t } from "../i18n";
import type { Item } from "../items";
import type { Prefs } from "../prefs";
import type { Lang } from "../types";
import { IconBtn, Segmented } from "../ui";
import { KindIcon } from "./common";

export interface ExplorerProps {
  lang: Lang;
  items: Item[];
  selection: string[];
  prefs: Prefs["explorer"];
  onPrefs: (patch: Partial<Prefs["explorer"]>) => void;
  onSelect: (ids: string[]) => void;
  onAdd: () => void;
  onRename: (id: string) => void;
  itemMenu: (id: string) => MenuEntry[];
  paneMenu: () => MenuEntry[];
}

export default function Explorer(p: ExplorerProps) {
  const [query, setQuery] = useState("");
  const T = (k: Parameters<typeof t>[1]) => t(p.lang, k);
  const list = useMemo(() => {
    const q = query.trim().toLowerCase();
    let out = p.items.filter((i) => (p.prefs.showDisabled || i.enabled) && (!q || i.name.toLowerCase().includes(q)));
    if (p.prefs.sort === "name") out = [...out].sort((a, b) => a.name.localeCompare(b.name));
    if (p.prefs.sort === "kind") out = [...out].sort((a, b) => a.kind.localeCompare(b.kind) || a.name.localeCompare(b.name));
    return out;
  }, [p.items, p.prefs.sort, p.prefs.showDisabled, query]);
  // reordering by drag only makes sense in the manual order with nothing filtered out
  const sortable = p.prefs.sort === "manual" && !query.trim() && list.length === p.items.length;
  const pane = useDroppable({ id: "explorer-pane", data: { type: "explorer-pane" } });

  const click = (id: string, e: React.MouseEvent) => {
    if (e.ctrlKey || e.metaKey) {
      p.onSelect(p.selection.includes(id) ? p.selection.filter((s) => s !== id) : [...p.selection, id]);
    } else if (e.shiftKey && p.selection.length) {
      const ids = list.map((i) => i.id);
      const a = ids.indexOf(p.selection[p.selection.length - 1]);
      const b = ids.indexOf(id);
      if (a < 0 || b < 0) return p.onSelect([id]);
      p.onSelect(ids.slice(Math.min(a, b), Math.max(a, b) + 1));
    } else p.onSelect([id]);
  };

  return (
    <div className="explorer" data-explorer>
      <div className="panel-bar">
        <label className="insp-search">
          <Search size={13} />
          <input value={query} placeholder={T("search")} onChange={(e) => setQuery(e.target.value)} data-explorer="search" />
        </label>
        <IconBtn label={T("newItem")} shortcut="Ctrl+N" onClick={p.onAdd} data-explorer="add">
          <Plus size={15} />
        </IconBtn>
      </div>
      <div className="panel-bar sub">
        <span className="muted">{T("sortBy")}</span>
        <Segmented
          name="explorer-sort"
          value={p.prefs.sort}
          onChange={(v) => p.onPrefs({ sort: v })}
          options={[
            { value: "manual", label: T("sortManual") },
            { value: "name", label: T("sortName") },
            { value: "kind", label: T("sortKind") },
          ]}
        />
      </div>
      <ContextArea entries={p.paneMenu} name="explorer-pane">
        <div className="explorer-list" ref={pane.setNodeRef} onClick={(e) => e.target === e.currentTarget && p.onSelect([])}>
          <SortableContext items={list.map((i) => `item:${i.id}`)} strategy={verticalListSortingStrategy} disabled={!sortable}>
            {list.map((it) => (
              <Row
                key={it.id}
                item={it}
                selected={p.selection.includes(it.id)}
                onClick={(e) => click(it.id, e)}
                onDoubleClick={() => p.onRename(it.id)}
                menu={() => p.itemMenu(it.id)}
                onMenu={() => !p.selection.includes(it.id) && p.onSelect([it.id])}
              />
            ))}
          </SortableContext>
          {list.length === 0 && (
            <div className="empty-state">
              <CircleOff size={22} />
              <p>{query ? T("noResults") : T("emptyExplorer")}</p>
              {!query && (
                <button type="button" className="primary" onClick={p.onAdd}>
                  <Plus size={14} /> {T("newItem")}
                </button>
              )}
            </div>
          )}
        </div>
      </ContextArea>
    </div>
  );
}

function Row({
  item,
  selected,
  onClick,
  onDoubleClick,
  menu,
  onMenu,
}: {
  item: Item;
  selected: boolean;
  onClick: (e: React.MouseEvent) => void;
  onDoubleClick: () => void;
  menu: () => MenuEntry[];
  onMenu: () => void;
}) {
  const s = useSortable({ id: `item:${item.id}`, data: { type: "item", id: item.id, label: item.name } });
  return (
    <ContextArea entries={menu} onOpen={onMenu} name="item">
      <div
        ref={s.setNodeRef}
        className={`ex-row${selected ? " on" : ""}${s.isDragging ? " dragging" : ""}${item.enabled ? "" : " off"}`}
        style={{ transform: CSS.Translate.toString(s.transform), transition: s.transition }}
        data-item={item.id}
        aria-selected={selected}
        {...s.attributes}
        {...s.listeners}
        onClick={onClick}
        onDoubleClick={onDoubleClick}
      >
        <span className={`ex-dot c-${item.color}`} />
        <KindIcon kind={item.kind} />
        <span className="ex-name">{item.name}</span>
      </div>
    </ContextArea>
  );
}
