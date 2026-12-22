export type Lang = "pt" | "en";
export type Text = Record<Lang, string>;

/** One line of the Log panel (and of the status bar counters). */
export interface LogEntry {
  id: number;
  at: number;
  level: "info" | "warn" | "error";
  text: string;
  /** the item it is about, if any: a click selects it */
  item?: string;
}

/** What GET /api/settings answers (ymirland/server.py settings_payload; the folders: ymirland/home.py). */
export interface ServerSettings {
  name: string;
  slug: string;
  version: string;
  project_extension: string;
  /** the app folder: projects, samples, settings */
  home: string;
  home_default: string;
  home_exists: boolean;
  /** chosen for this run only (--home or the environment): Preferences cannot change it */
  home_fixed: boolean;
  home_source: "argument" | "env" | "saved" | "default" | null;
  projects: string;
  samples: string;
  config: string;
  settings_file: string;
  platform: string;
  /** every feature the server offers (POST /api/call/<name>) */
  features: string[];
}

/** One project in the app folder (list_projects). */
export interface ProjectSummary {
  name: string;
  folder: string;
  file: string;
  items: number;
  modified: number | null;
  /** time of its picture (GET /api/thumbnail), null when it has none */
  thumbnail?: number | null;
}

/** Another Forge app found on this computer (list_apps). */
export interface YmirLand {
  slug: string;
  name: string;
  kind: "installed" | "source" | "unknown";
  root: string;
  found_by: "linked" | "registry" | "path" | "installed" | "sibling";
  version: string | null;
  contract: boolean | null;
  features: string[];
  problem: string | null;
}

/** One optional provider as list_keys returns it: never the key itself. */
export interface ApiKeyRow {
  provider: "maptiler" | "opentopography" | "openrouter";
  name: string;
  uses: string[];
  signup: string;
  terms: string;
  source: "saved" | "env" | "none";
  hint?: string;
  status?: "ok" | "invalid" | "error" | "unchecked";
  message?: string;
  checked?: string;
  protected?: boolean;
}
