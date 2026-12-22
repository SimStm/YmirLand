// File ▸ Open project: the projects of the app folder (projects/) and the samples (samples/), from list_projects.
// A sample is never edited in place: "Use as a new project" copies it (new_project with sample).
import { Plus } from "lucide-react";
import { useEffect, useState } from "react";
import { api } from "../api";
import { t } from "../i18n";
import type { Lang, ProjectSummary } from "../types";
import { Modal, Spinner, toast } from "../ui";
import { ProjectPicture } from "./Welcome";

export default function ProjectsDialog({
  open,
  lang,
  onClose,
  onOpen,
  onNew,
}: {
  open: boolean;
  lang: Lang;
  onClose: () => void;
  /** open this project file */
  onOpen: (file: string) => void;
  /** create a project, optionally from a sample folder name */
  onNew: (sample?: string) => void;
}) {
  const [data, setData] = useState<{ folder: string; projects: ProjectSummary[]; samples: ProjectSummary[] } | null>(null);
  useEffect(() => {
    if (!open) return;
    setData(null);
    api.listProjects().then(setData, (e) => {
      toast((e as Error).message, "error");
      onClose();
    });
  }, [open, onClose]);
  const when = (m: number | null) => (m ? new Date(m * 1000).toLocaleString(lang === "pt" ? "pt-BR" : "en") : "");
  const folderName = (p: ProjectSummary) => p.folder.split("/").pop() ?? p.name;
  return (
    <Modal open={open} onClose={onClose} title={t(lang, "openProject")} wide="lg" name="projects">
      {!data ? (
        <Spinner />
      ) : (
        <div className="projects">
          <div className="projects-head">
            <h4 className="form-title">{t(lang, "projects")}</h4>
            <code className="path-box" title={data.folder}>
              {data.folder}
            </code>
            <button type="button" className="primary" data-projects="new" onClick={() => onNew()}>
              <Plus size={14} /> {t(lang, "newDocument")}
            </button>
          </div>
          {data.projects.length === 0 && <p className="muted">{t(lang, "noProjects")}</p>}
          <ul className="project-list">
            {data.projects.map((p) => (
              <li key={p.file}>
                <button type="button" data-project={p.name} onDoubleClick={() => onOpen(p.file)} onClick={() => onOpen(p.file)}>
                  <ProjectPicture project={p} />
                  <strong>{p.name}</strong>
                  <span className="muted">
                    {p.items} {t(lang, "itemsShort")} · {when(p.modified)}
                  </span>
                </button>
              </li>
            ))}
          </ul>
          <h4 className="form-title">{t(lang, "samples")}</h4>
          <ul className="project-list">
            {data.samples.map((p) => (
              <li key={p.file}>
                <span className="project-sample">
                  <strong>{p.name}</strong>
                  <span className="muted">
                    {p.items} {t(lang, "itemsShort")}
                  </span>
                </span>
                <button type="button" className="ghost" data-sample={folderName(p)} onClick={() => onNew(folderName(p))}>
                  <Plus size={13} /> {t(lang, "useSample")}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
    </Modal>
  );
}
