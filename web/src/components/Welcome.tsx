// The welcome window: start something new, open a project, begin from a real place, or go on with a recent one. The
// last project stays loaded behind it. It can be turned off here and in Preferences, and reopened from File.
import { FilePlus2, FolderOpen, Globe, History, X } from "lucide-react";
import { Dialog } from "radix-ui";
import { useEffect, useState, type ReactNode } from "react";
import { api, thumbnailUrl } from "../api";
import { APP } from "../brand";
import { t, type StringKey } from "../i18n";
import { TEMPLATES } from "../panels/TerrainPanels";
import { setPrefs, usePrefs } from "../prefs";
import type { Lang, ProjectSummary } from "../types";
import { Toggle } from "../ui";

/** A project's picture in 3D, with the one from above in its corner. */
export function ProjectPicture({ project }: { project: ProjectSummary }) {
  const view = thumbnailUrl(project);
  if (!view) return <span className="yl-picture yl-noimage" aria-hidden />;
  return (
    <span className="yl-picture" aria-hidden>
      <img src={view} alt="" loading="lazy" />
      <img src={thumbnailUrl(project, "map")!} alt="" loading="lazy" onError={(e) => e.currentTarget.remove()} />
    </span>
  );
}

export function Welcome({
  open,
  lang,
  onClose,
  onNew,
  onOpenFile,
  onOpen,
  onMap,
  onRecover,
  onTemplate,
  onSample,
  onAll,
  draft,
  epoch,
}: {
  open: boolean;
  lang: Lang;
  onClose: () => void;
  onNew: () => void;
  onOpenFile: () => void;
  onOpen: (file: string) => void;
  onMap: () => void;
  onRecover: () => void;
  onTemplate: (id: string) => void;
  onSample: (name: string) => void;
  onAll: () => void;
  /** an automatic backup exists */
  draft: boolean;
  /** changes after a save */
  epoch: number;
}) {
  const T = (k: StringKey) => t(lang, k);
  const { welcome } = usePrefs();
  const [data, setData] = useState<{ projects: ProjectSummary[]; samples: ProjectSummary[] } | null>(null);
  useEffect(() => {
    if (open) api.listProjects().then(setData, () => setData({ projects: [], samples: [] }));
  }, [open, epoch]);
  const recent = [...(data?.projects ?? [])].sort((a, b) => (b.modified ?? 0) - (a.modified ?? 0)).slice(0, 5);
  const when = (m: number | null) => (m ? new Date(m * 1000).toLocaleString(lang === "pt" ? "pt-BR" : "en", { dateStyle: "medium", timeStyle: "short" }) : "");
  const square = (id: string, icon: ReactNode, title: StringKey, help: StringKey, run: () => void, disabled = false) => (
    <button type="button" data-welcome={id} onClick={run} disabled={disabled}>
      {icon}
      <span>{T(title)}</span>
      <small>{T(help)}</small>
    </button>
  );
  return (
    <Dialog.Root open={open} onOpenChange={(o) => !o && onClose()}>
      <Dialog.Portal>
        <Dialog.Overlay className="modal-back" />
        <Dialog.Content className="modal yl-welcome" data-dialog="welcome" aria-describedby={undefined}>
          <header>
            <img src={APP.icon} alt="" />
            <div>
              <Dialog.Title>{APP.name}</Dialog.Title>
              <p className="muted">{APP.slogan[lang]}</p>
            </div>
            <Dialog.Close asChild>
              <button type="button" className="icon-btn" aria-label={T("close")} data-welcome="close">
                <X size={16} />
              </button>
            </Dialog.Close>
          </header>
          <div className="yl-welcome-body">
            <div className="yl-squares">
              {square("new", <FilePlus2 />, "newDocument", "welcomeNewHelp", onNew)}
              {square("open", <FolderOpen />, "welcomeOpen", "welcomeOpenHelp", onOpenFile)}
              {square("map", <Globe />, "realMap", "welcomeMapHelp", onMap)}
              {square("recover", <History />, "restoreYL", draft ? "welcomeRecoverHelp" : "noDraftYL", onRecover, !draft)}
            </div>
            <h3>
              {T("recentProjects")}
              <button type="button" className="ghost" data-welcome="all" onClick={onAll}>
                {T("allProjects")}
              </button>
            </h3>
            {data && !recent.length && <p className="muted">{T("noProjects")}</p>}
            <div className="yl-cards">
              {recent.map((p) => (
                <button type="button" key={p.file} data-recent={p.name} onClick={() => onOpen(p.file)} title={p.file}>
                  <ProjectPicture project={p} />
                  <span>
                    {p.name}
                    <small>{when(p.modified)}</small>
                  </span>
                </button>
              ))}
            </div>
            <h3>{T("templatesTitle")}</h3>
            <div className="yl-cards yl-models">
              {TEMPLATES.map((m) => (
                <button type="button" key={m.id} data-template={m.id} onClick={() => onTemplate(m.id)}>
                  <img src={`/templates/${m.id}.jpg`} alt="" />
                  <span>{T(m.label)}</span>
                </button>
              ))}
            </div>
            {!!data?.samples.length && (
              <p className="yl-samples muted">
                {T("samples")}:{" "}
                {data.samples.map((s) => {
                  const folder = s.folder.split("/").pop() ?? s.name;
                  return (
                    <button type="button" className="ghost" key={s.file} data-welcome-sample={folder} onClick={() => onSample(folder)}>
                      {s.name}
                    </button>
                  );
                })}
              </p>
            )}
          </div>
          <footer>
            <Toggle checked={welcome} onChange={(v) => setPrefs({ welcome: v })} label={T("welcomeShow")} data-pref="welcome" />
            <button type="button" className="primary" data-welcome="continue" onClick={onClose}>
              {T("welcomeContinue")}
            </button>
          </footer>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
