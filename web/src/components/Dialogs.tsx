// Preferences, keyboard shortcuts and About: the dialogs every Forge app has (knowledge/product/ui-shell.md).
import { Blocks, ExternalLink, FolderOpen, KeyRound, LayoutPanelLeft, Link2, RefreshCw, SlidersHorizontal, Unlink } from "lucide-react";
import { useEffect, useState } from "react";
import { ApiError, api, feature } from "../api";
import { APP, CREATOR } from "../brand";
import { t, tr, type StringKey } from "../i18n";
import { resetPrefs, setPrefs, usePrefs, type Prefs } from "../prefs";
import type { ApiKeyRow, YmirLand, Lang, ServerSettings } from "../types";
import { Modal, Segmented, Tabs, Toggle, confirmBox, promptBox, toast } from "../ui";
import type { Command } from "./Shell";

export type PrefsTab = "general" | "files" | "apps" | "keys" | "panels";

/** Optional providers: paste a key, test it with the provider, save it sealed; the key is never shown back. */
export function KeysPage({ lang, open }: { lang: Lang; open: boolean }) {
  const [rows, setRows] = useState<ApiKeyRow[] | null>(null);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  useEffect(() => {
    if (open) feature<{ keys: ApiKeyRow[] }>("list_keys").then((r) => setRows(r.keys), () => setRows([]));
  }, [open]);
  const act = async (provider: string, name: string, args: Record<string, unknown> = {}) => {
    setBusy(provider);
    try {
      const r = await feature<{ keys: ApiKeyRow[]; status?: string; message?: string }>(name, { provider, ...args });
      setRows(r.keys);
      if (name === "save_key") setDraft((d) => ({ ...d, [provider]: "" }));
      if (r.status) toast(r.message || t(lang, `key_${r.status}` as StringKey), r.status === "ok" ? "ok" : "error");
    } catch (e) {
      toast((e as Error).message, "error");
    } finally {
      setBusy("");
    }
  };
  return (
    <section className="prefs-page" data-pref="keys">
      <div className="block">
        <span>{t(lang, "apiKeysHelp")}</span>
        <ul className="app-list">
          {rows === null && <li className="muted">…</li>}
          {rows?.map((k) => (
            <li key={k.provider} data-key={k.provider} data-status={k.status ?? k.source}>
              <strong>{k.name}</strong>
              <span className="muted">
                {k.uses.map((u) => t(lang, `key_${u}` as StringKey)).join(", ")} ·{" "}
                {k.source === "none" ? t(lang, "keyNone") : `${k.hint ?? ""} · ${k.source === "env" ? t(lang, "keyEnv") : t(lang, `key_${k.status ?? "unchecked"}` as StringKey)}`}
                {k.checked && ` · ${k.checked.replace("T", " ")}`}
              </span>
              {k.message && k.status !== "ok" && <span className="field-error">{k.message}</span>}
              {k.status === "ok" && k.message && k.message !== "Valid" && <span className="muted">{k.message}</span>}
              <span className="path-row">
                <input
                  type="password"
                  autoComplete="off"
                  spellCheck={false}
                  aria-label={`${k.name} · ${t(lang, "keyPaste")}`}
                  placeholder={t(lang, "keyPaste")}
                  value={draft[k.provider] ?? ""}
                  onChange={(e) => setDraft((d) => ({ ...d, [k.provider]: e.target.value }))}
                />
                <button type="button" data-key-save disabled={!!busy || (draft[k.provider] ?? "").trim().length < 8} onClick={() => void act(k.provider, "save_key", { key: draft[k.provider].trim() })}>
                  <KeyRound size={13} /> {t(lang, "keySave")}
                </button>
                <button type="button" className="ghost" data-key-test disabled={!!busy || k.source === "none"} onClick={() => void act(k.provider, "test_key")}>
                  <RefreshCw size={13} /> {t(lang, "keyTest")}
                </button>
                <button type="button" className="ghost" disabled={!!busy || k.source !== "saved"} onClick={() => void act(k.provider, "delete_key")}>
                  <Unlink size={13} /> {t(lang, "keyRemove")}
                </button>
                <a href={k.signup} target="_blank" rel="noreferrer">
                  <ExternalLink size={12} /> {t(lang, "keyGet")}
                </a>
                <a href={k.terms} target="_blank" rel="noreferrer">
                  {t(lang, "keyTerms")}
                </a>
              </span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

/** A folder from the system's own dialog; where the computer has none (HTTP 501) or it fails, typed in a prompt.
 * Null when cancelled. */
async function askFolder(lang: Lang, title: string, message: string, value: string): Promise<string | null> {
  try {
    return (await api.pickNative({ mode: "folder", title, dir: value || undefined })).path;
  } catch (e) {
    if (!(e instanceof ApiError && e.status === 501)) toast((e as Error).message, "error");
    return promptBox({ title, message, value, ok: t(lang, "ok"), cancel: t(lang, "cancel") });
  }
}

type CacheInfo = { files: number; bytes: number; limit: number; freed: number };
const megabytes = (n: number) => `${(n / 1024 ** 2).toFixed(n < 10 * 1024 ** 2 ? 1 : 0)} MB`;

/** Map and elevation downloads kept in the app folder (geography_cache): size, limit and Clear. */
function DownloadCache({ lang, open }: { lang: Lang; open: boolean }) {
  const [info, setInfo] = useState<CacheInfo | null>(null);
  useEffect(() => {
    if (open) feature<CacheInfo>("geography_cache").then(setInfo, () => setInfo(null));
  }, [open]);
  const clear = async () => {
    try {
      const r = await feature<CacheInfo>("geography_cache", { clear: true });
      setInfo(r);
      toast(`${t(lang, "cacheClearedYL")} ${megabytes(r.freed)}`, "ok");
    } catch (e) {
      toast((e as Error).message, "error");
    }
  };
  return (
    <div className="block" data-pref="cache">
      <span>
        {t(lang, "downloadCacheYL")}. {t(lang, "cacheHelpYL")}
      </span>
      <span className="path-row">
        <code className="path-box" data-pref="cache-size">
          {info ? `${info.files} · ${megabytes(info.bytes)} / ${megabytes(info.limit)}` : "…"}
        </code>
        <button type="button" className="ghost" data-pref="cache-clear" disabled={!info?.files} onClick={() => void clear()}>
          {t(lang, "clearCacheYL")}
        </button>
      </span>
    </div>
  );
}

interface CardInfo {
  enabled: boolean;
  available: boolean;
  name: string | null;
  reason: string;
}

/** The card that runs the simulations. The choice is the server's, so exports and the command line follow it too. */
function GraphicsCard({ lang, open }: { lang: Lang; open: boolean }) {
  const [card, setCard] = useState<CardInfo | null>(null);
  useEffect(() => {
    if (open) feature<CardInfo>("graphics_card").then(setCard, () => setCard(null));
  }, [open]);
  const use = (on: boolean) => feature<CardInfo>("graphics_card", { use: on }).then(setCard, (e) => toast((e as Error).message, "error"));
  if (!card) return null;
  return (
    <div className="block" data-pref="gpu">
      <Toggle checked={card.enabled} onChange={(v) => void use(v)} label={t(lang, "gpuUse")} data-pref="gpuUse" />
      <span className="muted" data-pref="gpu-name" title={card.reason}>
        {card.available ? card.name : t(lang, card.enabled ? "gpuNone" : "gpuOff")}
      </span>
    </div>
  );
}

export function PrefsDialog({
  open,
  lang,
  onClose,
  onResetLayout,
  onSettings,
}: {
  open: boolean;
  lang: Lang;
  onClose: () => void;
  onResetLayout: () => void;
  onSettings: (s: ServerSettings) => void;
}) {
  const p = usePrefs();
  const [cfg, setCfg] = useState<ServerSettings | null>(null);
  useEffect(() => {
    if (open) api.settings().then(setCfg, () => setCfg(null));
  }, [open]);
  const [tab, setTab] = useState<PrefsTab>("general");
  const [apps, setApps] = useState<YmirLand[] | null>(null);
  const loadApps = (probe = false) =>
    api.listApps(probe).then(
      (r) => setApps(r.apps),
      () => setApps([]),
    );
  useEffect(() => {
    if (open) void loadApps();
  }, [open]);
  const setHome = async (path: string) => {
    try {
      let copy = false;
      if (path) copy = await confirmBox({ title: t(lang, "homeFolder"), message: t(lang, "homeCopyAsk"), ok: t(lang, "homeCopy"), cancel: t(lang, "homeNoCopy") });
      const r = await api.setHome(path, copy);
      setCfg(r);
      onSettings(r);
      toast(t(lang, "folderChanged"), "ok", { detail: r.home });
    } catch (e) {
      toast((e as Error).message, "error");
    }
  };
  const linkApp = async () => {
    const dir = await askFolder(lang, t(lang, "linkApp"), t(lang, "linkAppAsk"), "");
    if (!dir?.trim()) return;
    try {
      const r = await api.linkApp(dir.trim());
      toast(`${r.linked.name} ${r.linked.version ?? ""}`, "ok", { title: t(lang, "appLinked"), detail: r.linked.root });
      void loadApps();
    } catch (e) {
      toast((e as Error).message, "error");
    }
  };
  const ex = (patch: Partial<Prefs["explorer"]>) => setPrefs((x) => ({ explorer: { ...x.explorer, ...patch } }));
  const ins = (patch: Partial<Prefs["inspector"]>) => setPrefs((x) => ({ inspector: { ...x.inspector, ...patch } }));
  return (
    <Modal
      open={open}
      onClose={onClose}
      title={t(lang, "preferences")}
      wide="lg"
      name="prefs"
      footer={
        <>
          <button
            type="button"
            className="ghost"
            data-prefs="reset"
            onClick={() => {
              resetPrefs();
              onResetLayout();
              toast(t(lang, "prefsReset"));
            }}
          >
            {t(lang, "resetAll")}
          </button>
          <span className="spacer" />
          <span className="muted">{t(lang, "prefsSaved")}</span>
          <button type="button" className="primary" onClick={onClose}>
            {t(lang, "close")}
          </button>
        </>
      }
    >
      <Tabs
        name="prefs"
        value={tab}
        onChange={setTab}
        tabs={[
          {
            id: "general",
            label: t(lang, "prefsGeneral"),
            icon: <SlidersHorizontal size={14} />,
            content: (
              <section className="prefs-page">
                  <div className="form-row">
                    <span>{t(lang, "language")}</span>
                    <Segmented name="lang" value={p.lang} onChange={(v) => setPrefs({ lang: v })} options={[{ value: "pt", label: "Português" }, { value: "en", label: "English" }]} />
                  </div>
                  <div className="form-row">
                    <span>{t(lang, "theme")}</span>
                    <Segmented
                      name="theme"
                      value={p.theme}
                      onChange={(v) => setPrefs({ theme: v })}
                      options={[
                        { value: "dark", label: t(lang, "themeDark") },
                        { value: "light", label: t(lang, "themeLight") },
                        { value: "system", label: t(lang, "themeSystem") },
                      ]}
                    />
                  </div>
                  <div className="form-row">
                    <span>{t(lang, "accent")}</span>
                    <div className="accents">
                      {(["green", "blue", "amber", "violet"] as const).map((a) => (
                        <button key={a} type="button" className={`accent-dot a-${a}${p.accent === a ? " on" : ""}`} aria-label={a} data-accent={a} onClick={() => setPrefs({ accent: a })} />
                      ))}
                    </div>
                  </div>
                  <div className="form-row">
                    <span>{t(lang, "density")}</span>
                    <Segmented
                      name="density"
                      value={p.density}
                      onChange={(v) => setPrefs({ density: v })}
                      options={[
                        { value: "comfortable", label: t(lang, "densityComfortable") },
                        { value: "compact", label: t(lang, "densityCompact") },
                      ]}
                    />
                  </div>
                  <Toggle checked={p.confirmDelete} onChange={(v) => setPrefs({ confirmDelete: v })} label={t(lang, "confirmDelete")} data-pref="confirmDelete" />
                  <Toggle checked={p.welcome} onChange={(v) => setPrefs({ welcome: v })} label={t(lang, "welcomeShow")} data-pref="welcomeShow" />
                  <GraphicsCard lang={lang} open={open} />
              </section>
            ),
          },
          {
            id: "files",
            label: t(lang, "homeFolder"),
            icon: <FolderOpen size={14} />,
            content: (
              <section className="prefs-page">
                  <div className="block">
                    <span>
                      {t(lang, "homeFolder")}. {t(lang, "homeFolderHelp")}
                    </span>
                    <span className="path-row">
                      <code className="path-box" data-pref="home" title={cfg?.home}>
                        {cfg?.home ?? "…"}
                      </code>
                      <button
                        type="button"
                        data-pref="home-change"
                        disabled={!cfg || cfg.home_fixed}
                        onClick={async () => {
                          const dir = await askFolder(lang, t(lang, "homeFolder"), t(lang, "homeFolderAsk"), cfg?.home ?? "");
                          if (dir?.trim() && dir.trim() !== cfg?.home) void setHome(dir.trim());
                        }}
                      >
                        <FolderOpen size={14} /> {t(lang, "changeFolder")}
                      </button>
                      <button type="button" className="ghost" data-pref="home-default" disabled={!cfg || cfg.home_fixed || cfg.home === cfg.home_default} onClick={() => void setHome("")}>
                        {t(lang, "useDefault")}
                      </button>
                      <button type="button" className="ghost" disabled={!cfg?.home_exists} onClick={() => cfg && api.reveal(cfg.home).catch((e) => toast((e as Error).message, "error"))}>
                        {t(lang, "openFolder")}
                      </button>
                    </span>
                    {cfg?.home_fixed && <span className="muted">{t(lang, "homeFixed")}</span>}
                  </div>
                  <DownloadCache lang={lang} open={open} />
              </section>
            ),
          },
          {
            id: "apps",
            label: t(lang, "forgeApps"),
            icon: <Blocks size={14} />,
            content: (
              <section className="prefs-page" data-pref="apps">
                  <div className="block">
                    <span>{t(lang, "forgeAppsHelp")}</span>
                    <ul className="app-list">
                      {apps === null && <li className="muted">…</li>}
                      {apps?.length === 0 && <li className="muted">{t(lang, "forgeAppsNone")}</li>}
                      {apps?.map((a) => (
                        <li key={a.slug} data-app={a.slug} data-problem={a.problem ? true : undefined}>
                          <strong>{a.name}</strong>
                          <span className="muted">
                            {a.version ?? ""} · {t(lang, `kind_${a.kind}` as StringKey)} · {t(lang, `found_${a.found_by}` as StringKey)}
                            {a.contract === false && ` · ${t(lang, "noContract")}`}
                          </span>
                          <code className="path-box" title={a.root}>
                            {a.root}
                          </code>
                          {a.problem && <span className="field-error">{a.problem}</span>}
                          {a.found_by === "linked" && (
                            <button type="button" className="ghost" onClick={() => api.unlinkApp(a.slug).then(() => loadApps(), (e) => toast((e as Error).message, "error"))}>
                              <Unlink size={13} /> {t(lang, "unlinkApp")}
                            </button>
                          )}
                        </li>
                      ))}
                    </ul>
                    <span className="path-row">
                      <button type="button" data-pref="app-link" onClick={() => void linkApp()}>
                        <Link2 size={14} /> {t(lang, "linkApp")}
                      </button>
                      <button type="button" className="ghost" data-pref="app-probe" onClick={() => void loadApps(true)}>
                        <RefreshCw size={13} /> {t(lang, "probeApps")}
                      </button>
                    </span>
                  </div>
              </section>
            ),
          },
          {
            id: "keys",
            label: t(lang, "apiKeys"),
            icon: <KeyRound size={14} />,
            content: <KeysPage lang={lang} open={open && tab === "keys"} />,
          },
          {
            id: "panels",
            label: t(lang, "panels"),
            icon: <LayoutPanelLeft size={14} />,
            content: (
              <section className="prefs-page">
                  <h4 className="form-title">{t(lang, "panel_explorer")}</h4>
                  <Toggle checked={p.explorer.showDisabled} onChange={(v) => ex({ showDisabled: v })} label={t(lang, "showDisabled")} data-pref="showDisabled" />
                  <h4 className="form-title">{t(lang, "panel_inspector")}</h4>
                  <Toggle checked={p.inspector.inlineHelp} onChange={(v) => ins({ inlineHelp: v })} label={t(lang, "inlineHelp")} data-pref="inlineHelp" />
                  <h4 className="form-title">{t(lang, "layout")}</h4>
                  <button type="button" onClick={onResetLayout} data-prefs="reset-layout">
                    {t(lang, "resetLayout")}
                  </button>
              </section>
            ),
          },
        ]}
      />
    </Modal>
  );
}

/** Every command with a shortcut, by group, plus the mouse gestures the app documents. */
export function ShortcutsDialog({ open, lang, onClose, commands, mouse }: { open: boolean; lang: Lang; onClose: () => void; commands: Command[]; mouse: [string, StringKey][] }) {
  const groups = [...new Set(commands.filter((c) => c.shortcut).map((c) => c.group))];
  return (
    <Modal open={open} onClose={onClose} title={t(lang, "shortcuts")} wide="lg" name="shortcuts">
      <div className="shortcut-cols">
        {groups.map((g) => (
          <section key={g}>
            <h4 className="form-title">{g}</h4>
            <dl className="shortcuts">
              {commands
                .filter((c) => c.group === g && c.shortcut)
                .map((c) => (
                  <div key={c.id}>
                    <dt>{c.label}</dt>
                    <dd>
                      <kbd>{c.shortcut}</kbd>
                    </dd>
                  </div>
                ))}
            </dl>
          </section>
        ))}
        {mouse.length > 0 && (
          <section>
            <h4 className="form-title">{t(lang, "mouse")}</h4>
            <dl className="shortcuts">
              {mouse.map(([k, v]) => (
                <div key={k}>
                  <dt>{t(lang, v)}</dt>
                  <dd>
                    <kbd>{k}</kbd>
                  </dd>
                </div>
              ))}
            </dl>
          </section>
        )}
      </div>
    </Modal>
  );
}

/** Logo, slogan, what the app is, privacy line, creator with links and the Sims.dev logos, version and folders. */
export function AboutDialog({ open, lang, onClose, version, home }: { open: boolean; lang: Lang; onClose: () => void; version: string; home: string }) {
  return (
    <Modal open={open} onClose={onClose} title={t(lang, "about")} name="about">
      <div className="about">
        <div className="about-head">
          <img className="about-logo" src={APP.logo} alt={APP.name} draggable={false} />
          <h3 className="about-name">{APP.name}</h3>
          <p className="about-slogan">{tr(lang, APP.slogan)}</p>
        </div>
        <p>{tr(lang, APP.about)}</p>
        <p className="muted">{t(lang, "aboutOffline")}</p>
        {APP.site && (
          <p className="about-links">
            <a href={APP.site} target="_blank" rel="noopener noreferrer">
              <ExternalLink size={12} />
              {APP.site.replace(/^https?:\/\//, "")}
            </a>
          </p>
        )}
        <section className="about-creator" data-about="creator">
          <h4>{t(lang, "aboutCreator")}</h4>
          <p>
            <strong>{CREATOR.name}</strong>
          </p>
          <div className="about-links">
            {CREATOR.links.map((l) => (
              <a key={l.href} href={l.href} target="_blank" rel="noopener noreferrer">
                <ExternalLink size={12} />
                {l.label}
              </a>
            ))}
          </div>
          <a className="about-logos" href="https://sims.dev.br" target="_blank" rel="noopener noreferrer" aria-label="Sims.dev">
            <img className="square" src="/brand/simsdev-new-logo-square-750.png" alt="" draggable={false} />
            <img src="/brand/simsdev-new-logo-text.png" alt="Sims.dev" draggable={false} />
          </a>
        </section>
        <p className="muted about-meta">
          {APP.name} {version}
          <br />
          {t(lang, "homeFolder")}: <code>{home}</code>
        </p>
      </div>
    </Modal>
  );
}
