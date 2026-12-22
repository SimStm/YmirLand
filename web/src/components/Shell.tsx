// The desktop-style chrome: menu bar, context menus, command palette and status bar. Every action is a `Command`; the
// same object feeds the menu bar, the context menus, the palette, the shortcuts dialog and the keyboard handler.
import { Command as Cmdk } from "cmdk";
import { AlertTriangle, Check, ChevronRight, CircleAlert, CircleCheck, Info, Search } from "lucide-react";
import { ContextMenu, Dialog, Menubar } from "radix-ui";
import type { ReactNode } from "react";
import { t } from "../i18n";
import type { Lang } from "../types";
import { Spinner } from "../ui";

export interface Command {
  id: string;
  label: string;
  /** shown in the palette as a group heading, and in the shortcuts dialog */
  group: string;
  shortcut?: string;
  icon?: ReactNode;
  run: () => void;
  disabled?: boolean;
  /** a toggle or a radio choice that is on */
  checked?: boolean;
  /** hidden from the palette (still in the menus) */
  menuOnly?: boolean;
  /** drawn in the error colour (delete, discard) */
  danger?: boolean;
}
export type MenuEntry = Command | "sep" | { label: string; icon?: ReactNode; items: MenuEntry[] };
export interface Menu {
  id: string;
  label: string;
  items: MenuEntry[];
}

const itemClass = (c: Command) => `menu-item${c.danger ? " danger" : ""}`;
const lead = (c: Command) => (c.checked ? <Check size={14} /> : (c.icon ?? <span className="menu-gap" />));

function BarEntry({ e }: { e: MenuEntry }) {
  if (e === "sep") return <Menubar.Separator className="menu-sep" />;
  if ("items" in e) {
    return (
      <Menubar.Sub>
        <Menubar.SubTrigger className="menu-item">
          {e.icon ?? <span className="menu-gap" />}
          <span className="menu-label">{e.label}</span>
          <ChevronRight size={13} className="menu-chev" />
        </Menubar.SubTrigger>
        <Menubar.Portal>
          <Menubar.SubContent className="menu" sideOffset={2} alignOffset={-4}>
            {e.items.length === 0 ? <div className="menu-empty">—</div> : e.items.map((x, i) => <BarEntry key={i} e={x} />)}
          </Menubar.SubContent>
        </Menubar.Portal>
      </Menubar.Sub>
    );
  }
  return (
    <Menubar.Item className={itemClass(e)} disabled={e.disabled} onSelect={e.run} data-cmd={e.id}>
      {lead(e)}
      <span className="menu-label">{e.label}</span>
      {e.shortcut && <kbd>{e.shortcut}</kbd>}
    </Menubar.Item>
  );
}

export function MenuBar({ menus }: { menus: Menu[] }) {
  return (
    <Menubar.Root className="menubar">
      {menus.map((m) => (
        <Menubar.Menu key={m.id}>
          <Menubar.Trigger className="menubar-trigger" data-menu={m.id}>
            {m.label}
          </Menubar.Trigger>
          <Menubar.Portal>
            <Menubar.Content className="menu" align="start" sideOffset={4}>
              {m.items.map((e, i) => (
                <BarEntry key={i} e={e} />
              ))}
            </Menubar.Content>
          </Menubar.Portal>
        </Menubar.Menu>
      ))}
    </Menubar.Root>
  );
}

function CtxEntry({ e }: { e: MenuEntry }) {
  if (e === "sep") return <ContextMenu.Separator className="menu-sep" />;
  if ("items" in e) {
    return (
      <ContextMenu.Sub>
        <ContextMenu.SubTrigger className="menu-item">
          {e.icon ?? <span className="menu-gap" />}
          <span className="menu-label">{e.label}</span>
          <ChevronRight size={13} className="menu-chev" />
        </ContextMenu.SubTrigger>
        <ContextMenu.Portal>
          <ContextMenu.SubContent className="menu" sideOffset={2} alignOffset={-4}>
            {e.items.length === 0 ? <div className="menu-empty">—</div> : e.items.map((x, i) => <CtxEntry key={i} e={x} />)}
          </ContextMenu.SubContent>
        </ContextMenu.Portal>
      </ContextMenu.Sub>
    );
  }
  return (
    <ContextMenu.Item className={itemClass(e)} disabled={e.disabled} onSelect={e.run} data-cmd={e.id}>
      {lead(e)}
      <span className="menu-label">{e.label}</span>
      {e.shortcut && <kbd>{e.shortcut}</kbd>}
    </ContextMenu.Item>
  );
}

/**
 * Right-click menu over `children` (one element; it must accept a ref). `entries` is read when the menu opens, so it
 * can depend on what was clicked; `onOpen` runs first (select the clicked item there). Name it with `name` for tests
 * (`data-context=<name>` on the menu).
 */
export function ContextArea({
  entries,
  children,
  onOpen,
  name,
}: {
  entries: MenuEntry[] | (() => MenuEntry[]);
  children: ReactNode;
  onOpen?: () => void;
  name?: string;
}) {
  const list = typeof entries === "function" ? entries : () => entries;
  return (
    <ContextMenu.Root onOpenChange={(o) => o && onOpen?.()}>
      <ContextMenu.Trigger asChild>{children}</ContextMenu.Trigger>
      <ContextMenu.Portal>
        <ContextMenu.Content className="menu" data-context={name} collisionPadding={8}>
          {list().map((e, i) => (
            <CtxEntry key={i} e={e} />
          ))}
        </ContextMenu.Content>
      </ContextMenu.Portal>
    </ContextMenu.Root>
  );
}

export function CommandPalette({ open, onClose, commands, lang }: { open: boolean; onClose: () => void; commands: Command[]; lang: Lang }) {
  const groups = [...new Set(commands.map((c) => c.group))];
  return (
    <Dialog.Root open={open} onOpenChange={(o) => !o && onClose()}>
      <Dialog.Portal>
        <Dialog.Overlay className="modal-back" />
        <Dialog.Content className="palette" data-dialog="palette" aria-describedby={undefined}>
          <Dialog.Title className="sr-only">{t(lang, "commandPalette")}</Dialog.Title>
          <Cmdk loop>
            <div className="palette-input">
              <Search size={15} />
              <Cmdk.Input autoFocus placeholder={t(lang, "paletteHint")} />
            </div>
            <Cmdk.List>
              <Cmdk.Empty className="menu-empty">{t(lang, "noResults")}</Cmdk.Empty>
              {groups.map((g) => (
                <Cmdk.Group key={g} heading={g}>
                  {commands
                    .filter((c) => c.group === g && !c.menuOnly && !c.disabled)
                    .map((c) => (
                      <Cmdk.Item
                        key={c.id}
                        value={`${g} ${c.label} ${c.id}`}
                        data-cmd={c.id}
                        onSelect={() => {
                          onClose();
                          window.setTimeout(c.run, 0);
                        }}
                      >
                        {lead(c)}
                        <span className="menu-label">{c.label}</span>
                        {c.shortcut && <kbd>{c.shortcut}</kbd>}
                      </Cmdk.Item>
                    ))}
                </Cmdk.Group>
              ))}
            </Cmdk.List>
          </Cmdk>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

export type AppStatus = "idle" | "working" | "ready" | "error";

/**
 * The bottom line: state (with a spinner while working), the error / warning counters (a click opens the Log),
 * free app-specific text in the middle, then `right` items and the app name + version.
 */
export function StatusBar({
  lang,
  status,
  busyText,
  errors,
  warnings,
  center,
  right,
  appName,
  version,
  onLog,
}: {
  lang: Lang;
  status: AppStatus;
  /** a long job in progress (save, export…): replaces the state text */
  busyText: string | null;
  errors: number;
  warnings: number;
  center?: ReactNode;
  right?: ReactNode;
  appName: string;
  version: string;
  onLog: () => void;
}) {
  const working = status === "working" || !!busyText;
  return (
    <footer className="statusbar" data-status={status}>
      <span className={`sb-state ${working ? "working" : status}`}>
        {working ? <Spinner size={12} /> : status === "error" ? <CircleAlert size={12} /> : <CircleCheck size={12} />}
        {busyText ?? (status === "working" ? t(lang, "working") : status === "error" ? t(lang, "errors") : t(lang, "ready"))}
      </span>
      <button type="button" className="sb-btn" onClick={onLog} data-sb="log" title={t(lang, "panel_log")}>
        <CircleAlert size={12} className={errors ? "err" : ""} /> {errors}
        <AlertTriangle size={12} className={warnings ? "warn" : ""} /> {warnings}
      </button>
      {center && <span className="sb-center">{center}</span>}
      <span className="spacer" />
      {right}
      <span className="sb-app">
        {appName} {version}
      </span>
    </footer>
  );
}

/** Icon for a log level (Log panel, toasts). */
export const LevelIcon = ({ level, size = 13 }: { level: "info" | "warn" | "error"; size?: number }) =>
  level === "error" ? <CircleAlert size={size} /> : level === "warn" ? <AlertTriangle size={size} /> : <Info size={size} />;
