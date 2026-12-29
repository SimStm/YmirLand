// The only place the page talks to the local server (ymirland/server.py). Contract: knowledge/product/server.md.
import type { YmirLand, ProjectSummary, ServerSettings } from "./types";
import type { Doc } from "./items";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public data: Record<string, unknown> = {},
  ) {
    super(message);
  }
}

async function call<T>(method: "GET" | "POST", path: string, body?: unknown, headers: Record<string, string> = {}): Promise<T> {
  const res = await fetch(path, {
    method,
    headers: body === undefined ? headers : { "Content-Type": "application/json", ...headers },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({ error: `HTTP ${res.status}` }));
  if (!res.ok) throw new ApiError(res.status, String(data.error ?? `HTTP ${res.status}`), data);
  return data as T;
}

export interface SavedLayout {
  name: string;
  file: string;
  modified: number;
  /** the file as stored; checked with parseLayoutFile */
  data: unknown;
}

/** A project document as stored: the envelope (format, version, app, dates) plus the demo `Doc`. */
export type StoredDoc = Doc & Record<string, unknown>;
export interface ProjectRef {
  project: ProjectSummary;
  document: StoredDoc;
}

/** Run one of the app's features (ymirland/api.py): the same code the CLI and the MCP server run. */
export const feature = <T>(name: string, args: Record<string, unknown> = {}) => call<T>("POST", `/api/call/${name}`, args);

/** Where a long feature call is (GET /api/task). */
export interface TaskState {
  stage: string;
  stages: string[];
  done: number;
  total: number;
  seconds: number;
  cancelled: boolean;
  /** Every planned stage, in order. */
  checklist: Check[];
}
export interface Check {
  stage: string;
  state: "waiting" | "running" | "done" | "failed" | "skipped";
  done: number;
  total: number;
  seconds: number;
  error: string;
}
/** Run a feature under a name, so it can be followed (`api.task`) and cancelled (`api.cancelTask`). */
export const featureTask = <T>(id: string, name: string, args: Record<string, unknown>) =>
  call<T>("POST", `/api/call/${name}`, args, { "X-Task": id });

/** Body of `POST /api/pick`: the system's own open / save / choose-folder dialog. */
export interface PickNativeOptions {
  mode: "open" | "save" | "folder";
  title: string;
  /** folder to start in (full path) */
  dir?: string;
  /** suggested file name (save) */
  name?: string;
  /** file types: ".tif,.tiff" style list or a single extension */
  ext?: string;
}

export const api = {
  settings: () => call<ServerSettings>("GET", "/api/settings"),
  setHome: (home: string, copy = false) => call<ServerSettings>("POST", "/api/settings", { home, copy }),
  /** The project a double click on its file asked for (one use). */
  opening: (id: string) => call<{ path: string }>("GET", `/api/open?id=${encodeURIComponent(id)}`),
  listProjects: () => feature<{ folder: string; projects: ProjectSummary[]; samples: ProjectSummary[] }>("list_projects", { samples: true }),
  newProject: (name: string, sample?: string) => feature<ProjectRef>("new_project", sample ? { name, sample } : { name }),
  readProject: (project: string) => feature<ProjectRef>("read_project", { project }),
  saveProject: (document: StoredDoc, project?: string, saveAs?: string) =>
    feature<ProjectRef>("save_project", { document, ...(saveAs ? { save_as: saveAs } : { project }), thumbnail: false }),
  exportProject: (project: string, format: "json" | "csv") => feature<{ file: string; format: string; items: number }>("export_project", { project, format }),
  listApps: (probe = false) => feature<{ registry: string; linked: Record<string, string>; apps: YmirLand[] }>("list_apps", { probe }),
  linkApp: (path: string) => feature<{ linked: YmirLand }>("link_app", { path }),
  unlinkApp: (app: string) => feature<{ removed: boolean }>("unlink_app", { app }),
  pickNative: (o: PickNativeOptions) => call<{ path: string | null }>("POST", "/api/pick", o),
  reveal: (path: string) => call<{ ok: boolean; path: string }>("POST", "/api/reveal", { path }),
  task: (id: string) => call<TaskState>("GET", `/api/task?id=${encodeURIComponent(id)}`),
  cancelTask: (id: string) => call<unknown>("POST", "/api/task/cancel", { id }),
  /** Draws the project's pictures (3D from a fixed place, and from above) and keeps them in its file. */
  drawThumbnail: (project: string, width: number) => feature<unknown>("project_thumbnail", { project, width }),
  layouts: () => call<{ dir: string; layouts: SavedLayout[] }>("GET", "/api/layouts"),
  saveLayout: (name: string, layout: unknown) => call<{ name: string; file: string; created: boolean }>("POST", "/api/layouts", { name, layout }),
  deleteLayout: (name: string) => call<{ ok: boolean; name: string }>("POST", "/api/layouts/delete", { name }),
  renameLayout: (name: string, to: string) => call<{ ok: boolean; name: string; from: string }>("POST", "/api/layouts/rename", { name, to }),
};

/** A project's picture; `at` (its time) makes the browser load a new one after a save. */
export const thumbnailUrl = (p: ProjectSummary, kind: "view" | "map" = "view") =>
  p.thumbnail ? `/api/thumbnail?project=${encodeURIComponent(p.file)}&kind=${kind}&at=${p.thumbnail}` : null;
export const mapTile = (z: number, x: number, y: number, again = 0) => `/api/map?z=${z}&x=${x}&y=${y}${again ? `&again=${again}` : ""}`;
