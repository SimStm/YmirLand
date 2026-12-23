// The application shell: title bar with menus, dockable panels, status bar, dialogs and the document state.
// Structure and behaviour: knowledge/product/ui-shell.md. A new app keeps this file's skeleton (look, commands, menus,
// keys, dock, dialogs) and replaces the demo document (items.ts) and the demo panels (panels/).
import {
  DndContext,
  DragOverlay,
  KeyboardSensor,
  PointerSensor,
  TouchSensor,
  pointerWithin,
  rectIntersection,
  useSensor,
  useSensors,
  type CollisionDetection,
  type DragEndEvent,
  type DragStartEvent,
} from "@dnd-kit/core";
import { restrictToWindowEdges } from "@dnd-kit/modifiers";
import { sortableKeyboardCoordinates } from "@dnd-kit/sortable";
import {
  Copy,
  Download,
  Flag,
  FolderOpen,
  Globe,
  Home,
  Info as InfoIcon,
  Languages,
  LayoutPanelLeft,
  ListTree,
  MessageSquareHeart,
  Moon,
  Pencil,
  Plus,
  Redo2,
  Save,
  ScrollText,
  Search,
  SlidersHorizontal,
  SquareDashed,
  Sun,
  Trash2,
  Undo2,
  Workflow,
  X,
} from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from "react";
import { ApiError, api, feature, type StoredDoc } from "./api";
import { APP } from "./brand";
import { AboutDialog, PrefsDialog, ShortcutsDialog } from "./components/Dialogs";
import Dock, { layoutAfterDrop } from "./components/Dock";
import FeedbackDialog from "./components/FeedbackDialog";
import ProjectsDialog from "./components/ProjectsDialog";
import { CommandPalette, MenuBar, StatusBar, type AppStatus, type Command, type Menu, type MenuEntry } from "./components/Shell";
import { Welcome } from "./components/Welcome";
import type { Report } from "./evaluate";
import { applyFocus, clampNode, follow, type ChangeGraph } from "./focus";
import { t, type StringKey } from "./i18n";
import * as items from "./items";
import { append, keys, layout as placeNodes, operations, starter } from "./terrainGraph";
import { History } from "./panels/History";
import MapArea, { type UseArea } from "./panels/MapArea";
import NodesPanel from "./panels/NodesPanel";
import { TEMPLATES, initialView, Library, Properties } from "./panels/TerrainPanels";
import {
  FIXED_PANELS,
  LAYOUT_REV,
  MAX_INSTANCES,
  PRESETS,
  addPanel,
  isInstance,
  layoutFile,
  loadLayout,
  nextInstanceId,
  panelsOf,
  parseLayoutFile,
  removePanel,
  setActive,
  withNodes,
  type LayoutDoc,
  type LayoutNode,
} from "./layout";
import Editor, { type PinTo } from "./panels/Editor";
import Explorer from "./panels/Explorer";
import Inspector from "./panels/Inspector";
import Log from "./panels/Log";
import { defaultEditor, editorDefaults, getPrefs, setPrefs, usePrefs, type EditorCfg } from "./prefs";
import type { LogEntry, ProjectSummary, ServerSettings } from "./types";
import { IconBtn, confirmBox, promptBox, toast } from "./ui";

type DialogName = "prefs" | "shortcuts" | "about" | "feedback" | "palette" | "projects" | "welcome";

/** A key when the two graphs differ in one setting of one node, so dragging its slider is one undo step. */
function sameField(a: items.TerrainGraph, b: items.TerrainGraph): string | undefined {
  if (a.nodes.length !== b.nodes.length || a.output !== b.output) return undefined;
  const nodes = a.nodes.map((_, i) => i).filter((i) => a.nodes[i] !== b.nodes[i]);
  if (nodes.length !== 1) return undefined;
  const [before, after] = [a.nodes[nodes[0]], b.nodes[nodes[0]]] as Record<string, unknown>[];
  const fields = [...new Set([...Object.keys(before), ...Object.keys(after)])].filter((k) => before[k] !== after[k]);
  const plain = fields.length === 1 && ["number", "string"].includes(typeof after[fields[0]]) && !(keys as readonly string[]).includes(fields[0]);
  return plain ? `node.${nodes[0]}.${fields[0]}` : undefined;
}

const MERGE_MS = 800; // edits to the same field within this time are one undo step

/** Tabs are found under the pointer only (a body drop is worked out by the dock from the pointer, see Dock.tsx); a
 * keyboard drag has no pointer, so it uses overlap. */
const collision: CollisionDetection = (args) => (args.pointerCoordinates ? pointerWithin(args) : rectIntersection(args));

export default function App() {
  const prefs = usePrefs();
  const lang = prefs.lang;
  const T = (k: StringKey) => t(lang, k);

  const [server, setServer] = useState<ServerSettings | null>(null);
  const [doc, setDoc] = useState<items.Doc>(() => items.sampleDoc());
  /** the project on disk the document belongs to (null: not saved in a project yet) */
  const [project, setProject] = useState<ProjectSummary | null>(null);
  /** the stored document's other keys (format, version, app, dates), kept as read so a save writes them back */
  const envelope = useRef<Record<string, unknown>>({});
  const [dirty, setDirty] = useState(false);
  const [view,setView]=useState(()=>{
    try {return {...initialView,...JSON.parse(localStorage.getItem("ymirland.view")??"{}")} as typeof initialView;}
    catch {return initialView;}
  });
  useEffect(()=>{try{localStorage.setItem("ymirland.view",JSON.stringify(view));}catch{/* optional */}},[view]);
  const [backed,setBacked]=useState(false);
  useEffect(()=>{
    setBacked(false);
    if(!dirty)return;
    const timer=window.setTimeout(()=>{
      try {localStorage.setItem("ymirland.draft",JSON.stringify(doc));setBacked(true);}
      catch {toast(t(lang,"failedBackupYL"),"warn");}
    },1300);
    return ()=>clearTimeout(timer);
  },[doc,dirty,lang]);
  const [inHistory,setHistory]=useState(false);
  const [epoch,refreshHistory]=useState(0);
  const [library,setLibrary]=useState(true);
  const graph = useMemo(() => doc.graph ?? starter(doc.terrain?.erosion ?? 4), [doc.graph, doc.terrain?.erosion]);
  /** the node Properties shows (null: the final output); what each view shows is `pins` */
  const [picked, setPicked] = useState<number | null>(null);
  const selected = clampNode(picked ?? -1, graph);
  /** the graph as panels edit it: `output` is the selected node (focus.ts) */
  const focused = useMemo(() => ({ ...graph, output: selected }), [graph, selected]);
  const [pins, setPins] = useState<Record<string, PinTo>>({});
  const [report, setReport] = useState<Report>();
  const [costs, setCosts] = useState<Map<number, number>>(new Map());
  const [failures, setFailures] = useState<Map<number, string>>(new Map());
  const forget = () => {
    setPicked(null);
    setPins({});
    setReport(undefined);
    setCosts(new Map());
    setFailures(new Map());
  };
  const updateGraph: ChangeGraph = (next, how = {}) => {
    const made = applyFocus(graph, next, how);
    if (!panels.includes("inspector")) showPanel("inspector");
    setSelection([]);
    if (how.replace) forget();
    if (how.removed) {
      const gone = how.removed;
      const moved = <V,>(old: Map<number, V>) => new Map([...old].flatMap(([i, v]) => ((j) => (j === null ? [] : [[j, v] as [number, V]]))(follow(i, gone))));
      setPins((p) => Object.fromEntries(Object.entries(p).map(([k, v]) => [k, typeof v === "number" ? follow(v, gone) : v])));
      setCosts(moved);
      setFailures(moved);
    }
    setPicked(made.selected);
    if (next.nodes === graph.nodes && next.variables === graph.variables && next.world === graph.world && made.graph.output === graph.output) return;
    edit((d) => ({ ...d, graph: made.graph, ...(how.terrain && { terrain: { ...(d.terrain ?? items.defaults), ...how.terrain } }) }), sameField(graph, made.graph));
  };
  const setFinal = (node: number) => node !== graph.output && edit((d) => ({ ...d, graph: { ...graph, output: node } }));
  const addReport = (r: Report) => {
    setReport(r);
    setCosts((old) => new Map([...old, ...r.profile.map((c) => [c.node, c.ms] as [number, number])]));
  };
  const addFailure = (node: number, message: string) =>
    setFailures((old) => {
      if ((old.get(node) ?? "") === message) return old;
      const next = new Map(old);
      if (message) next.set(node, message);
      else next.delete(node);
      return next;
    });
  const [area, setArea] = useState<"terrain" | "map">("terrain");
  const [mapOpened, setMapOpened] = useState(false);
  const showArea = (a: "terrain" | "map") => {
    if (a === "map") setMapOpened(true);
    setArea(a);
  };
  const [selection, setSelection] = useState<string[]>([]);
  const [log, setLog] = useState<LogEntry[]>([]);
  const [busyText, setBusyText] = useState<string | null>(null);
  const [dialog, setDialog] = useState<DialogName | null>(() => (getPrefs().welcome ? "welcome" : null));
  const closeDialog = useCallback(() => setDialog(null), []);
  const [layout, setLayoutState] = useState<LayoutNode>(() => loadLayout(getPrefs().layout, getPrefs().layoutRev));
  const [maximized, setMaximized] = useState<string | null>(null);
  const [drag, setDrag] = useState<{ type: string; label: string } | null>(null);
  /** the dock layouts saved in the library folder (`<library>/layouts/*.json`), valid ones only */
  const [savedLayouts, setSavedLayouts] = useState<{ name: string; doc: LayoutDoc }[]>([]);

  const past = useRef<items.Doc[]>([]);
  const future = useRef<items.Doc[]>([]);
  const lastEdit = useRef<{ key: string; at: number } | null>(null);
  const docRef = useRef(doc);
  docRef.current = doc;
  const logId = useRef(0);

  const panels = panelsOf(layout);
  const editors = panels.filter(isInstance);

  const setLayout = useCallback((l: LayoutNode) => {
    setLayoutState(l);
    setPrefs({ layout: l, layoutRev: LAYOUT_REV });
  }, []);

  const addLog = useCallback((level: LogEntry["level"], text: string, item?: string) => {
    setLog((l) => [...l.slice(-499), { id: ++logId.current, at: Date.now(), level, text, item }]);
  }, []);

  // ---- look: theme, accent, density, language ---------------------------------------------------------------------
  useEffect(() => {
    const media = window.matchMedia("(prefers-color-scheme: light)");
    const apply = () => {
      const root = document.documentElement;
      root.dataset.theme = prefs.theme === "system" ? (media.matches ? "light" : "dark") : prefs.theme;
      root.dataset.accent = prefs.accent;
      root.dataset.density = prefs.density;
      root.lang = lang === "pt" ? "pt-BR" : "en";
    };
    apply();
    media.addEventListener("change", apply);
    return () => media.removeEventListener("change", apply);
  }, [prefs.theme, prefs.accent, prefs.density, lang]);
  useEffect(() => {
    document.title = `${dirty ? "• " : ""}${doc.name} — ${APP.name}`;
  }, [doc.name, dirty]);

  // ---- server: settings, presence ----------------------------------------------------------------------------------
  useEffect(() => {
    api.settings().then(
      (s) => {
        setServer(s);
        addLog("info", `${APP.name} ${s.version} · ${s.home}`);
        const last = getPrefs().lastProject;
        const asked = new URLSearchParams(location.search).get("open");
        if (asked) {
          history.replaceState(null, "", location.pathname);
          setDialog(null);
          api.opening(asked).then(
            (o) => loadProject(o.path),
            () => void (last && loadProject(last, true)),
          );
        } else if (last) void loadProject(last, true);
      },
      () => addLog("warn", t(getPrefs().lang, "serverMissing")),
    );
  }, [addLog]);
  // Presence: the desktop program stops its server once no window has sent a heartbeat for a while, or shortly after
  // the last window says goodbye (ymirland/server.py, Presence). A plain `serve` ignores both.
  useEffect(() => {
    const beat = () => void fetch("/api/heartbeat", { method: "POST" }).catch(() => {});
    const bye = () => navigator.sendBeacon?.("/api/bye");
    beat();
    const timer = window.setInterval(beat, 15000);
    window.addEventListener("pagehide", bye);
    return () => {
      window.clearInterval(timer);
      window.removeEventListener("pagehide", bye);
    };
  }, []);
  // leaving with unsaved changes asks first
  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => {
      e.preventDefault();
    };
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  // ---- document edits (undo / redo) ---------------------------------------------------------------------------------
  /** Apply a pure edit; `mergeKey` folds quick edits of one field (typing, dragging a slider) into one undo step. */
  const edit = (fn: (d: items.Doc) => items.Doc, mergeKey?: string) => {
    const before = docRef.current;
    const next = fn(before);
    if (next === before) return;
    const now = Date.now();
    const merge = mergeKey && lastEdit.current?.key === mergeKey && now - lastEdit.current.at < MERGE_MS;
    if (!merge) {
      past.current = [...past.current.slice(-199), before];
      future.current = [];
    }
    lastEdit.current = mergeKey ? { key: mergeKey, at: now } : null;
    docRef.current = next;
    setDoc(next);
    setDirty(true);
  };
  const undo = () => {
    const prev = past.current.pop();
    if (!prev) return;
    future.current.push(docRef.current);
    lastEdit.current = null;
    docRef.current = prev;
    setDoc(prev);
    setDirty(true);
  };
  const redo = () => {
    const next = future.current.pop();
    if (!next) return;
    past.current.push(docRef.current);
    lastEdit.current = null;
    docRef.current = next;
    setDoc(next);
    setDirty(true);
  };

  const select = (ids: string[]) => setSelection(ids);
  const nameOf = (id: string) => docRef.current.items.find((i) => i.id === id)?.name ?? id;

  const addItem = (at?: number) => {
    let made = "";
    edit((d) => {
      const r = items.addItem(d, T("newItem"), at);
      made = r.id;
      return r.doc;
    });
    if (made) {
      select([made]);
      addLog("info", `${T("added")}: ${nameOf(made)}`, made);
    }
  };
  const rename = async (id: string) => {
    const it = docRef.current.items.find((i) => i.id === id);
    if (!it) return;
    const name = await promptBox({ title: T("rename"), message: T("fieldName"), value: it.name, ok: T("ok"), cancel: T("cancel") });
    if (name == null || name.trim() === it.name) return;
    const next = items.updateItem(docRef.current, id, { name });
    if (next === docRef.current) return toast(T("errorName"), "error");
    edit(() => next);
  };
  const duplicate = (ids: string[]) => {
    if (!ids.length) return;
    let made: string[] = [];
    edit((d) => {
      const r = items.duplicateItems(d, ids);
      made = r.ids;
      return r.doc;
    });
    select(made);
  };
  const remove = async (ids: string[]) => {
    if (!ids.length) return;
    const label = ids.length === 1 ? nameOf(ids[0]) : `${ids.length} ${T("selectedItems")}`;
    if (getPrefs().confirmDelete && !(await confirmBox({ title: `${T("delete")}: ${label}`, message: T("deleteAsk"), ok: T("delete"), cancel: T("cancel"), danger: true }))) return;
    edit((d) => items.removeItems(d, ids));
    setSelection((s) => s.filter((x) => !ids.includes(x)));
    addLog("warn", `${T("deleted")}: ${label}`);
  };

  const discardOk = async () =>
    !dirty || (await confirmBox({ title: T("unsavedTitle"), message: T("unsavedMessage"), ok: T("discard"), cancel: T("cancel"), danger: true }));
  /** Show a document read from (or written to) the server, with a fresh undo history. */
  const show = (ref: { project: ProjectSummary; document: StoredDoc }) => {
    const { name, items: list, ...rest } = ref.document;
    const parsed = items.DocSchema.safeParse({ name, items: list, terrain: rest.terrain, graph: rest.graph });
    if (!parsed.success) throw new Error(parsed.error.issues[0]?.message ?? "bad document");
    envelope.current = rest;
    past.current = [];
    future.current = [];
    docRef.current = parsed.data;
    setDoc(parsed.data);
    setProject(ref.project);
    setSelection([]);
    forget();
    setDirty(false);
    setPrefs({ lastProject: ref.project.file });
  };
  const loadProject = async (file: string, quiet = false) => {
    try {
      show(await api.readProject(file));
      if (!quiet) toast(docRef.current.name, "ok", { title: T("opened"), detail: file });
      addLog("info", `${T("opened")}: ${file}`);
    } catch (e) {
      if (quiet) setPrefs({ lastProject: null });
      else toast((e as Error).message, "error");
      addLog(quiet ? "warn" : "error", `${file}: ${(e as Error).message}`);
    }
  };
  /** New project (File ▸ New, a sample, a template or a real area): asks the name, creates the folder on disk. */
  const newDoc = async (sample?: string, start?: { graph: items.TerrainGraph; name: string; terrain?: Partial<typeof items.defaults> }) => {
    if (!(await discardOk())) return;
    const name = await promptBox({ title: T("newDocument"), message: T("projectName"), value: start?.name ?? sample ?? T("untitled"), ok: T("ok"), cancel: T("cancel") });
    if (!name?.trim()) return;
    try {
      const ref = await api.newProject(name.trim(), sample);
      show(ref);
      setDialog(null);
      setArea("terrain");
      if (start) {
        const document = { ...envelope.current, ...docRef.current, graph: start.graph, ...(start.terrain && { terrain: { ...(docRef.current.terrain ?? items.defaults), ...start.terrain } }) } as StoredDoc;
        show(await api.saveProject(document, ref.project.file));
      }
      toast(ref.project.name, "ok", { title: T("projectCreated"), detail: ref.project.folder, action: { label: T("openFolder"), run: () => void api.reveal(ref.project.folder) } });
      addLog("info", `${T("projectCreated")}: ${ref.project.folder}`);
    } catch (e) {
      toast((e as Error).message, "error");
    }
  };
  const openDoc = async (file?: string) => {
    if (!file) return setDialog("projects");
    if (!(await discardOk())) return;
    setDialog(null);
    await loadProject(file);
  };
  /** A project file picked with the system's own dialog; without one, the list of projects. */
  const openFile = async () => {
    try {
      const { path } = await api.pickNative({ mode: "open", title: T("welcomeOpen"), ext: server?.project_extension, dir: server?.projects });
      if (path) await openDoc(path);
    } catch (e) {
      if (!(e instanceof ApiError && e.status === 501)) toast((e as Error).message, "error");
      setDialog("projects");
    }
  };
  /** A real area becomes a project, three more nodes, or the whole graph. */
  const useArea = async (mode: UseArea, made: items.TerrainGraph, name: string) => {
    if (mode === "project") return newDoc(undefined, { graph: made, name });
    setArea("terrain");
    if (mode === "replace") return updateGraph(made, { replace: true });
    const n = graph.nodes.length;
    const below = Math.max(...placeNodes(graph.nodes).map((p) => p.y)) + 240;
    const spots = placeNodes(made.nodes);
    const nodes = made.nodes.map((b, i) => {
      const moved = { ...b, x: spots[i].x, y: below + spots[i].y };
      for (const k of keys) if (moved[k] !== undefined) moved[k] = moved[k]! + n;
      return moved;
    });
    edit((d) => ({ ...d, graph: { ...graph, nodes: [...graph.nodes, ...nodes] } }));
    setPicked(n + made.output);
  };
  /** The project's pictures, for the welcome window and the file manager; drawn by the core after the save. */
  const picture = (file: string) =>
    api.drawThumbnail(file, view.width).then(
      () => refreshHistory((v) => v + 1),
      (e) => addLog("warn", `${T("noPicture")}: ${(e as Error).message}`),
    );
  /** Save into the project (or, the first time, into a new project named by the user). */
  const save = async (): Promise<ProjectSummary | null> => {
    const document = { ...envelope.current, ...docRef.current } as StoredDoc;
    try {
      let saveAs: string | undefined;
      if (!project) {
        const name = await promptBox({ title: T("save"), message: T("projectName"), value: docRef.current.name, ok: T("save"), cancel: T("cancel") });
        if (!name?.trim()) return null;
        saveAs = name.trim();
      }
      const ref = await api.saveProject(document, project?.file, saveAs);
      envelope.current = (({ name: _n, items: _i, ...rest }) => rest)(ref.document);
      setProject(ref.project);
      refreshHistory(v=>v+1);
      setPrefs({ lastProject: ref.project.file });
      setDirty(false);
      toast(ref.project.name, "ok", { title: T("saved"), detail: ref.project.file });
      addLog("info", `${T("saved")}: ${ref.project.file}`);
      void picture(ref.project.file);
      return ref.project;
    } catch (e) {
      toast((e as Error).message, "error");
      addLog("error", (e as Error).message);
      return null;
    }
  };
  /** The main action of the title bar: export the project (export_project writes into its exports/ folder). */
  const buildOptions=()=>({
    tile_resolution:view.tiles?view.tileResolution??0:0,
    detail:view.tiles && view.tileResolution && view.tiles*(view.tileResolution-1)>=
      2*Math.round(((view.draft?257:doc.terrain?.size??513)-1)*view.side/100)?view.detail??0:0,
    tiles:view.tiles??0,target:view.target??"generic",vertical:view.verticalRange??2048,tolerance:view.tolerance??0,formats:view.formats??[],width:items.groundWidth(graph,view.width),profile:view.draft?"draft":"full",
    extent:[view.left/100,view.top/100,view.side/100]});
  const queueBuild=async()=>{
    const proj=dirty||!project?await save():project;
    if(!proj)return;
    await feature("enqueue_build",{project:proj.file,...buildOptions()});
    refreshHistory(v=>v+1);
  };
  const exportDoc = async () => {
    const proj = dirty || !project ? await save() : project;
    if (!proj) return;
    setBusyText(T("exporting"));
    try {
      const r = await feature<{file:string;bytes:number;mesh?:{target_met:boolean|null;max_error_m:number}}>("build_terrain",{project:proj.file,...buildOptions()});
      toast(`${(r.bytes/1048576).toFixed(2)} MiB · ZIP`, "ok", { title: T("exported"), detail: r.file, action: { label: T("openFolder"), run: () => void api.reveal(r.file) } });
      if(r.mesh?.target_met===false)toast(T("meshWarnYL")+" · "+r.mesh.max_error_m.toFixed(3)+" m","warn");
      addLog("info", `${T("exported")}: ${r.file}`);
    } catch (e) {
      toast((e as Error).message, "error");
      addLog("error", (e as Error).message);
    } finally {
      refreshHistory(v=>v+1);
      setBusyText(null);
    }
  };

  // ---- panels --------------------------------------------------------------------------------------------------------
  const showPanel = (panel: string) => {
    setMaximized(null);
    setLayout(addPanel(layout, panel));
  };
  const closePanel = (panel: string) => {
    const next = removePanel(layout, panel);
    if (!next) return; // the last panel stays
    if (maximized === panel) setMaximized(null);
    setLayout(next);
  };
  const togglePanel = (panel: string) => (panels.includes(panel) ? closePanel(panel) : showPanel(panel));
  const addEditor = () => {
    if (editors.length >= MAX_INSTANCES) return toast(T("maxEditors"), "info");
    const id = nextInstanceId(layout);
    // a new editor starts as a copy of the last one
    const last = editors[editors.length - 1];
    setPrefs((p) => ({ editors: { ...p.editors, [id]: { ...(last ? (p.editors[last] ?? editorDefaults(last)) : defaultEditor()) } } }));
    showPanel(id);
  };
  const applyPreset = (name: string) => {
    setMaximized(null);
    setLayout(PRESETS[name]());
  };
  const editorCfg = (id: string): EditorCfg => prefs.editors[id] ?? editorDefaults(id);
  const setEditorCfg = (id: string, patch: Partial<EditorCfg>) =>
    setPrefs((p) => ({ editors: { ...p.editors, [id]: { ...(p.editors[id] ?? editorDefaults(id)), ...patch } } }));
  /** the editor the zoom / grid commands act on: the first one on screen */
  const mainEditor = editors[0];

  // ---- saved layouts (<library>/layouts/<name>.json; format in layout.ts) ----------------------------------------------
  const refreshLayouts = useCallback(async () => {
    try {
      const r = await api.layouts();
      setSavedLayouts(
        r.layouts.flatMap((x) => {
          const p = parseLayoutFile(x.data);
          return p.ok ? [{ name: x.name, doc: p.doc }] : [];
        }),
      );
    } catch {
      /* no server: no saved layouts */
    }
  }, []);
  useEffect(() => {
    void refreshLayouts();
  }, [refreshLayouts]);
  const applyLayoutDoc = (d: LayoutDoc) => {
    setMaximized(null);
    if (Object.keys(d.panels).length) {
      setPrefs((p) => {
        const e = { ...p.editors };
        for (const [id, raw] of Object.entries(d.panels)) {
          try {
            e[id] = defaultEditor(raw as Partial<EditorCfg>);
          } catch {
            /* a broken setting keeps the current one */
          }
        }
        return { editors: e };
      });
    }
    // a layout saved before the graph was a panel of its own
    const older = !Object.values(d.panels).some((x) => "mode" in x);
    setLayout(older ? withNodes(d.layout) : d.layout);
  };
  const storeLayout = async (name: string, tree: LayoutNode, panelCfg: Record<string, unknown>) => {
    try {
      if (
        savedLayouts.some((l) => l.name.toLowerCase() === name.toLowerCase()) &&
        !(await confirmBox({ title: T("saveLayoutAs"), message: T("layoutReplace"), ok: T("save"), cancel: T("cancel") }))
      )
        return;
      const r = await api.saveLayout(name, layoutFile(name, tree, panelCfg));
      toast(r.name, "ok", { title: T("layoutSaved"), detail: r.file });
      await refreshLayouts();
    } catch (e) {
      toast(String((e as Error).message), "error");
    }
  };
  const saveLayoutAs = async () => {
    const name = await promptBox({ title: T("saveLayoutAs"), message: T("layoutName"), value: "", ok: T("save"), cancel: T("cancel") });
    if (name?.trim()) await storeLayout(name.trim(), layout, prefs.editors);
  };
  const importLayout = () => {
    const input = document.createElement("input");
    input.type = "file";
    input.accept = ".json,application/json";
    input.onchange = async () => {
      const f = input.files?.[0];
      if (!f) return;
      let raw: unknown;
      try {
        if (f.size > 1_000_000) throw new Error("too large");
        raw = JSON.parse(await f.text());
      } catch {
        return toast(T("layoutBadJson"), "error");
      }
      const r = parseLayoutFile(raw);
      if (!r.ok) return toast(T(r.error === "version" ? "layoutBadVersion" : r.error === "layout" ? "layoutBadLayout" : "layoutBadFormat"), "error");
      applyLayoutDoc(r.doc);
      await storeLayout(r.doc.name, r.doc.layout, r.doc.panels);
    };
    input.click();
  };
  const exportLayout = () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify(layoutFile("Layout", layout, prefs.editors), null, 2) + "\n"], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `${APP.slug}.layout.json`;
    a.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  const renameLayout = async (name: string) => {
    const to = await promptBox({ title: T("renameLayout"), message: T("layoutName"), value: name, ok: T("ok"), cancel: T("cancel") });
    if (!to?.trim() || to.trim() === name) return;
    try {
      await api.renameLayout(name, to.trim());
      toast(T("layoutRenamed"), "ok");
      await refreshLayouts();
    } catch (e) {
      toast(String((e as Error).message), "error");
    }
  };
  const deleteLayout = async (name: string) => {
    if (!(await confirmBox({ title: `${T("deleteLayout")}: ${name}`, message: T("layoutDeleteAsk"), ok: T("delete"), cancel: T("cancel"), danger: true }))) return;
    try {
      await api.deleteLayout(name);
      toast(T("layoutDeleted"), "ok");
      await refreshLayouts();
    } catch (e) {
      toast(String((e as Error).message), "error");
    }
  };

  // ---- drag and drop (tabs and explorer rows share one DndContext) -------------------------------------------------
  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
    useSensor(TouchSensor, { activationConstraint: { delay: 180, tolerance: 8 } }),
    useSensor(KeyboardSensor, { coordinateGetter: sortableKeyboardCoordinates }),
  );
  const panelTitle = (panel: string) =>
    isInstance(panel) ? `${T(editorCfg(panel).mode === "2d" ? "panel_view2d" : "panel_view3d")}${editors.length > 2 ? " " + panel.split(":")[1] : ""}` : T(`panel_${panel}` as StringKey);
  const onDragStart = (e: DragStartEvent) => {
    const d = e.active.data.current as { type?: string; panel?: string; label?: string } | undefined;
    if (d?.type === "tab" && d.panel) setDrag({ type: "tab", label: panelTitle(d.panel) });
    else if (d?.type === "item") setDrag({ type: "item", label: d.label ?? "" });
  };
  const onDragEnd = (e: DragEndEvent) => {
    setDrag(null);
    const d = e.active.data.current as { type?: string; id?: string } | undefined;
    if (d?.type === "tab") {
      const next = layoutAfterDrop(layout, e);
      if (next) setLayout(next);
      return;
    }
    const o = e.over?.data.current as { type?: string; id?: string } | undefined;
    if (d?.type === "item" && d.id && o?.type === "item" && o.id && o.id !== d.id) {
      const to = docRef.current.items.findIndex((i) => i.id === o.id);
      edit((doc) => items.moveItem(doc, d.id!, to));
    }
  };

  // ---- commands (menus, palette, shortcuts, context menus) ---------------------------------------------------------
  const toggleTheme = () => setPrefs({ theme: document.documentElement.dataset.theme === "light" ? "dark" : "light" });
  const G = { file: T("menuFile"), edit: T("menuEdit"), view: T("menuView"), help: T("menuHelp"), demo: T("menuDemo") };
  const one = selection.length === 1 ? selection[0] : null;
  const c: Record<string, Command> = {
    recover:{id:"recover",group:G.file,label:T("restoreYL"),run:async()=>{
      const raw=localStorage.getItem("ymirland.draft");
      const saved=raw&&items.DocSchema.safeParse(JSON.parse(raw));
      if(!saved||!saved.success){toast(T("noDraftYL"),"info");return;}
      if(!await confirmBox({title:T("restoreYL"),message:T("recoverYL"),ok:T("restoreYL"),cancel:T("cancel")}))return;
      envelope.current={};setSelection([]);forget();setDialog(null);setProject(null);past.current=[];future.current=[];
      docRef.current=saved.data;setDoc(saved.data);setDirty(true);
    }},
    welcome: { id: "welcome", group: G.file, label: T("welcomeTitle") + "…", icon: <Home size={14} />, run: () => setDialog("welcome") },
    openFile: { id: "openFile", group: G.file, label: T("welcomeOpen") + "…", icon: <FolderOpen size={14} />, run: () => void openFile() },
    areaTerrain: { id: "areaTerrain", group: G.view, label: T("terrainArea"), checked: area === "terrain", run: () => showArea("terrain") },
    areaMap: { id: "areaMap", group: G.view, label: T("realMap"), icon: <Globe size={14} />, checked: area === "map", run: () => showArea("map") },
    setFinal: { id: "setFinal", group: T("graphYL"), label: T("setFinal"), icon: <Flag size={14} />, run: () => setFinal(selected), disabled: selected === graph.output },
    floatView: { id: "floatView", group: G.view, label: T("floatView"), checked: prefs.floatView, run: () => setPrefs({ floatView: !prefs.floatView }) },
    nodeTimes: { id: "nodeTimes", group: G.view, label: T("nodeTimes"), checked: prefs.nodeTimes, run: () => setPrefs({ nodeTimes: !prefs.nodeTimes }) },
    newDoc: { id: "newDoc", group: G.file, label: T("newDocument") + "…", shortcut: "Ctrl+Shift+N", icon: <SquareDashed size={14} />, run: () => void newDoc() },
    open: { id: "open", group: G.file, label: T("openProject") + "…", shortcut: "Ctrl+O", icon: <FolderOpen size={14} />, run: () => void openDoc() },
    save: { id: "save", group: G.file, label: T("save"), shortcut: "Ctrl+S", icon: <Save size={14} />, run: () => void save() },
    export: { id: "export", group: G.file, label: T("export"), shortcut: "Ctrl+E", icon: <Download size={14} />, run: () => void exportDoc() },
    revealProject: { id: "revealProject", group: G.file, label: T("revealProject"), icon: <FolderOpen size={14} />, run: () => project && void api.reveal(project.folder).catch((e) => toast((e as Error).message, "error")), disabled: !project },
    prefs: { id: "prefs", group: G.file, label: T("preferences") + "…", shortcut: "Ctrl+,", icon: <SlidersHorizontal size={14} />, run: () => setDialog("prefs") },
    undo: { id: "undo", group: G.edit, label: T("undo"), shortcut: "Ctrl+Z", icon: <Undo2 size={14} />, run: undo, disabled: !past.current.length },
    redo: { id: "redo", group: G.edit, label: T("redo"), shortcut: "Ctrl+Y", icon: <Redo2 size={14} />, run: redo, disabled: !future.current.length },
    newItem: { id: "newItem", group: G.edit, label: T("newItem"), shortcut: "Ctrl+N", icon: <Plus size={14} />, run: () => addItem() },
    rename: { id: "rename", group: G.edit, label: T("rename") + "…", shortcut: "F2", icon: <Pencil size={14} />, run: () => one && void rename(one), disabled: !one },
    duplicate: { id: "duplicate", group: G.edit, label: T("duplicate"), shortcut: "Ctrl+D", icon: <Copy size={14} />, run: () => duplicate(selection), disabled: !selection.length },
    delete: { id: "delete", group: G.edit, label: T("delete"), shortcut: "Del", icon: <Trash2 size={14} />, run: () => void remove(selection), disabled: !selection.length, danger: true },
    selectAll: { id: "selectAll", group: G.edit, label: T("selectAll"), shortcut: "Ctrl+A", run: () => select(docRef.current.items.map((i) => i.id)) },
    newEditor: { id: "newEditor", group: G.view, label: T("newEditor"), icon: <LayoutPanelLeft size={14} />, run: addEditor },
    resetLayout: { id: "resetLayout", group: G.view, label: T("resetLayout"), run: () => applyPreset("default") },
    saveLayout: { id: "saveLayout", group: T("layout"), label: T("saveLayoutAs") + "…", run: () => void saveLayoutAs() },
    importLayout: { id: "importLayout", group: T("layout"), label: T("importLayout") + "…", run: importLayout },
    exportLayout: { id: "exportLayout", group: T("layout"), label: T("exportLayout"), run: exportLayout },
    zoomIn: { id: "zoomIn", group: G.view, label: T("zoomIn"), shortcut: "+", run: () => mainEditor && setEditorCfg(mainEditor, { zoom: Math.min(400, editorCfg(mainEditor).zoom + 10) }), disabled: !mainEditor },
    zoomOut: { id: "zoomOut", group: G.view, label: T("zoomOut"), shortcut: "-", run: () => mainEditor && setEditorCfg(mainEditor, { zoom: Math.max(50, editorCfg(mainEditor).zoom - 10) }), disabled: !mainEditor },
    grid: {
      id: "grid",
      group: G.view,
      label: T("showGrid"),
      shortcut: "G",
      checked: !!mainEditor && editorCfg(mainEditor).grid,
      run: () => mainEditor && setEditorCfg(mainEditor, { grid: !editorCfg(mainEditor).grid }),
      disabled: !mainEditor,
    },
    theme: { id: "theme", group: G.view, label: T("toggleTheme"), icon: <Moon size={14} />, run: toggleTheme },
    lang: { id: "lang", group: G.view, label: lang === "pt" ? "English" : "Português", icon: <Languages size={14} />, run: () => setPrefs({ lang: lang === "pt" ? "en" : "pt" }) },
    palette: { id: "palette", group: G.help, label: T("commandPalette"), shortcut: "Ctrl+K", icon: <Search size={14} />, run: () => setDialog("palette"), menuOnly: true },
    shortcuts: { id: "shortcuts", group: G.help, label: T("shortcuts"), shortcut: "F1", run: () => setDialog("shortcuts") },
    feedback: { id: "feedback", group: G.help, label: T("feedback") + "…", icon: <MessageSquareHeart size={14} />, run: () => setDialog("feedback") },
    about: { id: "about", group: G.help, label: T("about"), icon: <InfoIcon size={14} />, run: () => setDialog("about") },
    // Help > Test the UI: every feedback element of the shell, for checking the look of a new app
    demoToast: { id: "demoToast", group: G.demo, label: T("demoToast"), run: () => toast(T("demoToastText")) },
    demoToastOk: { id: "demoToastOk", group: G.demo, label: T("demoToastOk"), run: () => toast(T("demoToastText"), "ok") },
    demoToastWarn: { id: "demoToastWarn", group: G.demo, label: T("demoToastWarn"), run: () => toast(T("demoToastText"), "warn") },
    demoToastError: { id: "demoToastError", group: G.demo, label: T("demoToastError"), run: () => toast(T("demoToastText"), "error", { detail: "projects/Garden/Garden.ymirland" }) },
    demoToastAction: {
      id: "demoToastAction",
      group: G.demo,
      label: T("demoToastAction"),
      run: () => toast(T("demoToastText"), "ok", { title: T("exported"), detail: server?.home ?? "", action: { label: T("openFolder"), run: () => server && void api.reveal(server.home) } }),
    },
    demoConfirm: {
      id: "demoConfirm",
      group: G.demo,
      label: T("demoConfirm") + "…",
      run: async () => toast(String(await confirmBox({ title: T("demoConfirm"), message: T("demoConfirmText"), ok: T("ok"), cancel: T("cancel") }))),
    },
    demoPrompt: {
      id: "demoPrompt",
      group: G.demo,
      label: T("demoPrompt") + "…",
      run: async () => {
        const v = await promptBox({ title: T("demoPrompt"), message: T("fieldName"), value: "Forge", ok: T("ok"), cancel: T("cancel") });
        toast(v === null ? T("cancel") : `“${v}”`);
      },
    },
    demoBusy: {
      id: "demoBusy",
      group: G.demo,
      label: T("demoBusy"),
      run: () => {
        setBusyText(T("working"));
        window.setTimeout(() => setBusyText(null), 2000);
      },
    },
    demoWarn: { id: "demoWarn", group: G.demo, label: T("demoWarn"), run: () => addLog("warn", T("demoWarnText"), one ?? undefined) },
    demoError: { id: "demoError", group: G.demo, label: T("demoError"), run: () => addLog("error", T("demoErrorText"), one ?? undefined) },
  };
  const panelCmds: Command[] = [...FIXED_PANELS, ...editors].map((p) => ({
    id: `panel:${p}`,
    group: T("panels"),
    label: panelTitle(p),
    checked: panels.includes(p),
    run: () => togglePanel(p),
  }));
  const layoutCmds: Command[] = Object.keys(PRESETS).map((name) => ({
    id: `layout:${name}`,
    group: T("layout"),
    label: T(`layout_${name}` as StringKey),
    run: () => applyPreset(name),
  }));
  const userLayoutCmds: Command[] = savedLayouts.map((l) => ({ id: `layout:user:${l.name}`, group: T("layout"), label: l.name, run: () => applyLayoutDoc(l.doc) }));
  const renameLayoutCmds: Command[] = savedLayouts.map((l) => ({
    id: `layoutRename:${l.name}`,
    group: T("layout"),
    label: `${T("renameLayout")}: ${l.name}`,
    run: () => void renameLayout(l.name),
  }));
  const deleteLayoutCmds: Command[] = savedLayouts.map((l) => ({
    id: `layoutDelete:${l.name}`,
    group: T("layout"),
    label: `${T("deleteLayout")}: ${l.name}`,
    run: () => void deleteLayout(l.name),
    danger: true,
  }));
  const demoCmds = [c.demoToast, c.demoToastOk, c.demoToastWarn, c.demoToastError, c.demoToastAction, "sep", c.demoConfirm, c.demoPrompt, "sep", c.demoBusy, c.demoWarn, c.demoError] as MenuEntry[];
  const commands: Command[] = [...operations.map(op=>({id:"add:"+op,label:T("nodeAdd")+" · "+T(op),group:T("graphYL"),run:()=>updateGraph(append(focused,op))})),...Object.values(c), ...panelCmds, ...layoutCmds, ...userLayoutCmds, ...renameLayoutCmds, ...deleteLayoutCmds];
  const layoutMenu: MenuEntry = {
    label: T("layout"),
    items: [
      ...layoutCmds,
      ...(userLayoutCmds.length ? (["sep", ...userLayoutCmds] as MenuEntry[]) : []),
      "sep",
      c.saveLayout,
      c.importLayout,
      c.exportLayout,
      ...(userLayoutCmds.length
        ? ([
            { label: T("renameLayout"), items: renameLayoutCmds },
            { label: T("deleteLayout"), items: deleteLayoutCmds },
          ] as MenuEntry[])
        : []),
    ],
  };
  const menus: Menu[] = [
    { id: "file", label: G.file, items: [c.welcome, "sep", c.newDoc, c.open, c.openFile, c.recover, "sep", c.save, c.export, c.revealProject, "sep", c.prefs] },
    { id: "edit", label: G.edit, items: [c.undo, c.redo, "sep", c.newItem, c.rename, c.duplicate, c.delete, "sep", c.selectAll] },
    {
      id: "view",
      label: G.view,
      items: [c.areaTerrain, c.areaMap, "sep", layoutMenu, { label: T("panels"), items: panelCmds }, c.newEditor, c.resetLayout, "sep", c.floatView, c.nodeTimes, "sep", c.zoomIn, c.zoomOut, c.grid, "sep", c.theme, c.lang],
    },
    { id: "help", label: G.help, items: [c.palette, c.shortcuts, "sep", { label: G.demo, items: demoCmds }, "sep", c.feedback, "sep", c.about] },
  ];
  // context menus: built when they open, from the same commands
  const itemMenu = (id: string): MenuEntry[] => {
    const ids = selection.includes(id) ? selection : [id];
    return [
      { id: "ctx-rename", group: G.edit, label: T("rename") + "…", shortcut: "F2", icon: <Pencil size={14} />, run: () => void rename(id), disabled: ids.length > 1 },
      { id: "ctx-duplicate", group: G.edit, label: T("duplicate"), shortcut: "Ctrl+D", icon: <Copy size={14} />, run: () => duplicate(ids) },
      {
        label: T("moveTo"),
        items: [
          { id: "ctx-top", group: G.edit, label: T("moveTop"), run: () => edit((d) => items.moveItem(d, id, 0)) },
          { id: "ctx-bottom", group: G.edit, label: T("moveBottom"), run: () => edit((d) => items.moveItem(d, id, d.items.length)) },
        ],
      },
      "sep",
      { id: "ctx-delete", group: G.edit, label: T("delete"), shortcut: "Del", icon: <Trash2 size={14} />, run: () => void remove(ids), danger: true },
    ];
  };
  const paneMenu = (): MenuEntry[] => [
    { ...c.newItem, id: "ctx-new" },
    { ...c.selectAll, id: "ctx-selectAll", disabled: !doc.items.length },
    "sep",
    {
      label: T("sortBy"),
      items: (["manual", "name", "kind"] as const).map((s) => ({
        id: `ctx-sort-${s}`,
        group: G.view,
        label: T(s === "manual" ? "sortManual" : s === "name" ? "sortName" : "sortKind"),
        checked: prefs.explorer.sort === s,
        run: () => setPrefs((p) => ({ explorer: { ...p.explorer, sort: s } })),
      })),
    },
  ];
  const canvasMenu = (panel: string) => (): MenuEntry[] => {
    const cfg = editorCfg(panel);
    return [
      { ...c.newItem, id: "ctx-new" },
      "sep",
      { id: "ctx-zoomIn", group: G.view, label: T("zoomIn"), run: () => setEditorCfg(panel, { zoom: Math.min(800, cfg.zoom + 10) }) },
      { id: "ctx-zoomOut", group: G.view, label: T("zoomOut"), run: () => setEditorCfg(panel, { zoom: Math.max(50, cfg.zoom - 10) }) },
      { id: "ctx-zoomReset", group: G.view, label: T("zoomReset"), run: () => setEditorCfg(panel, { zoom: 100 }) },
      { id: "ctx-grid", group: G.view, label: T("showGrid"), checked: cfg.grid, run: () => setEditorCfg(panel, { grid: !cfg.grid }) },
      "sep",
      { id: "ctx-maximize", group: G.view, label: maximized === panel ? T("restore") : T("maximize"), run: () => setMaximized(maximized === panel ? null : panel) },
    ];
  };

  const live = useRef({ c, dialog, selection });
  live.current = { c, dialog, selection };
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const { c, dialog } = live.current;
      const el = e.target as HTMLElement | null;
      const typing = !!el?.closest?.("input, textarea, select, [contenteditable=true]");
      const mod = e.ctrlKey || e.metaKey;
      const k = e.key.toLowerCase();
      const run = (cmd: Command) => {
        e.preventDefault();
        if (!cmd.disabled) cmd.run();
      };
      if (mod && k === "k") return run(c.palette);
      if (mod && k === "s") return run(c.save);
      if (dialog) return; // the rest belongs to the app behind the dialog
      if (mod && e.shiftKey && k === "n") return run(c.newDoc);
      if (mod && k === "o") return run(c.open);
      if (mod && k === "e") return run(c.export);
      if (mod && k === ",") return run(c.prefs);
      if (e.key === "F1") return run(c.shortcuts);
      if (typing) return;
      if (mod && k === "z") return run(e.shiftKey ? c.redo : c.undo);
      if (mod && k === "y") return run(c.redo);
      if (mod && k === "n") return run(c.newItem);
      if (mod && k === "d") return run(c.duplicate);
      if (mod && k === "a") return run(c.selectAll);
      if (mod || e.altKey) return;
      if (e.key === "F2") return run(c.rename);
      if (e.key === "Delete") return run(c.delete);
      if (e.key === "Escape" && live.current.selection.length) return run({ ...c.selectAll, run: () => setSelection([]) });
      if (k === "g") return run(c.grid);
      if (k === "+" || k === "=") return run(c.zoomIn);
      if (k === "-") return run(c.zoomOut);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // ---- test hook (UI smoke test: scripts/ui_smoke.mjs) ---------------------------------------------------------------
  useEffect(() => {
    (window as unknown as { __app: unknown }).__app = {
      doc,
      dirty,
      selection,
      selected,
      pins,
      area,
      layout,
      panels,
      prefs,
      log,
      server,
      run: (id: string) => commands.find((x) => x.id === id)?.run(),
    };
  });

  // ---- render --------------------------------------------------------------------------------------------------------
  const errors = log.filter((l) => l.level === "error").length;
  const warnings = log.filter((l) => l.level === "warn").length;
  const status: AppStatus = busyText ? "working" : errors ? "error" : server ? "ready" : "idle";

  const icon = (panel: string): ReactNode =>
    isInstance(panel) ? (
      <LayoutPanelLeft size={13} />
    ) : panel === "explorer" ? (
      <ListTree size={13} />
    ) : panel === "nodes" ? (
      <Workflow size={13} className={failures.size ? "warn" : ""} />
    ) : panel === "inspector" ? (
      <SlidersHorizontal size={13} />
    ) : (
      <ScrollText size={13} className={errors ? "err" : warnings ? "warn" : ""} />
    );

  const flatViews = editors.filter((id) => editorCfg(id).mode === "2d");
  const viewOf = (id: string, extra?: ReactNode) => (
    <Editor
      key={id}
      id={id}
      lang={lang}
      cfg={editorCfg(id)}
      onCfg={(patch) => setEditorCfg(id, patch)}
      graph={graph}
      selected={selected}
      pin={pins[id] ?? null}
      onPin={(pin) => setPins((p) => ({ ...p, [id]: pin }))}
      change={updateGraph}
      terrain={doc.terrain}
      view={view}
      setView={setView}
      canvasMenu={canvasMenu(id)}
      draws={flatViews.length ? flatViews[0] === id : id === (editors[0] ?? "float")}
      onReport={addReport}
      onError={addFailure}
      extra={extra}
    />
  );

  const render = (panel: string): ReactNode => {
    if (panel === "explorer") {
      return (
        <div className="yl-side">
          <div className="yl-tabs">
            <button data-library aria-pressed={!inHistory&&library} onClick={()=>{setHistory(false);setLibrary(true)}}>{T("libYL")}</button>
            <button data-notes aria-pressed={!inHistory&&!library} onClick={()=>{setHistory(false);setLibrary(false)}}>{T("notesYL")}</button>
            <button data-history aria-pressed={inHistory} onClick={()=>setHistory(true)}>{T("historyYL")}</button>
          </div>
          {inHistory?<History key={project?.file} file={project?.file} lang={lang} epoch={epoch} doc={doc} enqueue={queueBuild}
            restore={snapshot=>{
              edit(current=>({...current,items:snapshot.items,graph:snapshot.graph,terrain:snapshot.terrain}));
              forget();setSelection([]);setHistory(false);setLibrary(true);
            }}/>:library?<Library graph={focused} documentGraph={graph} change={updateGraph} lang={lang} terrain={doc.terrain??items.defaults}
              applyPreset={({terrain,graph})=>{forget();setSelection([]);edit(d=>({...d,terrain,graph}));}}/>:<Explorer
          lang={lang}
          items={doc.items}
          selection={selection}
          prefs={prefs.explorer}
          onPrefs={(patch) => setPrefs((p) => ({ explorer: { ...p.explorer, ...patch } }))}
          onSelect={select}
          onAdd={() => addItem()}
          onRename={(id) => void rename(id)}
          itemMenu={itemMenu}
          paneMenu={paneMenu}
        />}</div>
      );
    }
    if (panel === "inspector") {
      if (library || !selection.length) return <Properties graph={focused} documentGraph={graph} onFinal={setFinal} lang={lang} change={updateGraph}
        settings={doc.terrain??items.defaults} configure={terrain=>edit(d=>({...d,terrain}),"terrain")} view={view} setView={setView}/>;
      return (
        <Inspector
          lang={lang}
          items={doc.items}
          selection={selection}
          prefs={prefs.inspector}
          onPrefs={(patch) => setPrefs((p) => ({ inspector: { ...p.inspector, ...patch } }))}
          onChange={(id, patch, key) => edit((d) => items.updateItem(d, id, patch), key)}
          onDuplicate={duplicate}
          onDelete={(ids) => void remove(ids)}
        />
      );
    }
    if (panel === "log") return <Log lang={lang} entries={log} onPick={(id) => select([id])} onClear={() => setLog([])} />;
    if (panel === "nodes") {
      const floating = prefs.floatView && !editors.length;
      return (
        <NodesPanel
          graph={focused}
          change={updateGraph}
          lang={lang}
          final={graph.output}
          pinned={[...editors, "float"].flatMap((id) => (typeof pins[id] === "number" ? [pins[id] as number] : []))}
          costs={costs}
          errors={failures}
          report={report}
          onFinal={setFinal}
          onPin={(node) => {
            const id = editors.find((e) => pins[e] === node) ?? editors[0] ?? "float";
            setPins((p) => ({ ...p, [id]: p[id] === node ? null : node }));
          }}
          floating={floating && viewOf("float", <IconBtn label={T("closeFloat")} data-close-float onClick={() => setPrefs({ floatView: false })}><X size={13} /></IconBtn>)}
        />
      );
    }
    if (isInstance(panel)) return viewOf(panel);
    return null;
  };

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={collision}
      onDragStart={onDragStart}
      onDragEnd={onDragEnd}
      onDragCancel={() => setDrag(null)}
      accessibility={{
        screenReaderInstructions: { draggable: T("mouseTab") },
        announcements: {
          onDragStart: () => (drag ? drag.label : undefined),
          onDragOver: ({ over }) => (over ? String((over.data.current as { panel?: string; label?: string } | undefined)?.panel ?? "") : undefined),
          onDragEnd: () => T("ok"),
          onDragCancel: () => T("cancel"),
        },
      }}
    >
      <div className="app" data-working={busyText ? true : undefined}>
        <header className="titlebar">
          <span className="brand" title={APP.name}>
            <img className="brand-icon" src={APP.icon} alt="" draggable={false} />
            <span className="brand-name">{APP.name}</span>
          </span>
          <MenuBar menus={menus} />
          <div className="yl-areas" role="group" aria-label={T("areas")}>
            {(["terrain", "map"] as const).map((a) => (
              <button type="button" key={a} data-area={a} aria-pressed={area === a} onClick={() => showArea(a)}>
                {T(a === "terrain" ? "terrainArea" : "realMap")}
              </button>
            ))}
          </div>
          <span className="tb-sep" />
          <IconBtn label={T("undo")} shortcut="Ctrl+Z" disabled={!past.current.length} onClick={undo} data-tb="undo">
            <Undo2 size={15} />
          </IconBtn>
          <IconBtn label={T("redo")} shortcut="Ctrl+Y" disabled={!future.current.length} onClick={redo} data-tb="redo">
            <Redo2 size={15} />
          </IconBtn>
          <IconBtn label={T("open")} shortcut="Ctrl+O" onClick={c.open.run} data-tb="open">
            <FolderOpen size={15} />
          </IconBtn>
          <IconBtn label={T("save")} shortcut="Ctrl+S" onClick={() => void save()} data-tb="save">
            <Save size={15} />
          </IconBtn>
          <span className="tb-doc">
            <input
              className="docname"
              value={doc.name}
              aria-label={T("documentName")}
              onChange={(e) => {
                const v = e.target.value;
                edit((d) => ({ ...d, name: v }), "doc.name");
              }}
            />
            <span className={`path${dirty ? " dirty" : ""}`} data-dirty={dirty || undefined} title={project?.file ?? T("notInProject")}>
              {project ? (dirty ? `${T("unsaved")} •` : T("savedState")) : T("notInProject")}
            </span>
          </span>
          <button type="button" className="tb-search" onClick={() => setDialog("palette")} data-tb="palette" title={`${T("commandPalette")} (Ctrl+K)`}>
            <Search size={13} />
            <span>{T("commandPalette")}</span>
            <kbd>Ctrl+K</kbd>
          </button>
          <IconBtn label={T("toggleTheme")} onClick={toggleTheme} data-tb="theme">
            {document.documentElement.dataset.theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
          </IconBtn>
          <button type="button" className="lang ghost" onClick={c.lang.run} data-tb="lang">
            {lang === "pt" ? "EN" : "PT"}
          </button>
          <button type="button" className="primary tb-main" onClick={() => void exportDoc()} data-tb="export" title={T("export")}>
            <Download size={14} />
            <span>{T("export")}</span>
          </button>
          <div className="progress" data-on={busyText ? true : undefined} role="progressbar" aria-hidden={!busyText} />
        </header>

        {mapOpened && (
          <div className="yl-area" hidden={area !== "map"}>
            <MapArea lang={lang} view={view} graph={graph} onUse={(mode, made, name) => void useArea(mode, made, name)} log={addLog} />
          </div>
        )}
        <div className="yl-area" hidden={area !== "terrain"}>
        <Dock
          layout={layout}
          onLayout={setLayout}
          render={render}
          title={panelTitle}
          icon={icon}
          onClose={closePanel}
          maximized={maximized && panels.includes(maximized) ? maximized : null}
          onMaximize={setMaximized}
          labels={{ close: T("closePanel"), maximize: T("maximize"), restore: T("restore") }}
        />
        </div>

        <StatusBar
          lang={lang}
          status={status}
          busyText={busyText}
          errors={errors}
          warnings={warnings}
          center={
            <>
              {doc.items.length} {T("itemsCount")}
              {backed && <span> · {T("draftSavedYL")}</span>}
              {selection.length > 0 && ` · ${selection.length} ${T("selectedItems")}`}
            </>
          }
          right={
            server && (
              <span className="sb-root" title={server.home}>
                {server.home}
              </span>
            )
          }
          appName={APP.name}
          version={server?.version ?? ""}
          onLog={() => {
            showPanel("log");
            setLayoutState((l) => setActive(l, "log"));
          }}
        />
      </div>

      <DragOverlay modifiers={[restrictToWindowEdges]} dropAnimation={null}>
        {drag ? <div className={`drag-chip ${drag.type}`}>{drag.label}</div> : null}
      </DragOverlay>

      <PrefsDialog open={dialog === "prefs"} lang={lang} onClose={() => setDialog(null)} onResetLayout={() => applyPreset("default")} onSettings={setServer} />
      <ShortcutsDialog
        open={dialog === "shortcuts"}
        lang={lang}
        onClose={() => setDialog(null)}
        commands={commands}
        mouse={[
          ["Ctrl / Shift + Click", "mouseMulti"],
          ["Right click", "mouseContext"],
          ["Double click", "mouseRename"],
          ["Drag a tab", "mouseTab"],
          ["Drag an item", "mouseReorder"],
        ]}
      />
      <FeedbackDialog open={dialog === "feedback"} lang={lang} onClose={() => setDialog(null)} />
      <AboutDialog open={dialog === "about"} lang={lang} onClose={() => setDialog(null)} version={server?.version ?? ""} home={server?.home ?? ""} />
      <Welcome
        open={dialog === "welcome"}
        lang={lang}
        onClose={closeDialog}
        epoch={epoch}
        draft={!!localStorage.getItem("ymirland.draft")}
        onNew={() => void newDoc()}
        onOpenFile={() => void openFile()}
        onOpen={(f) => void openDoc(f)}
        onAll={() => setDialog("projects")}
        onMap={() => {
          setDialog(null);
          showArea("map");
        }}
        onRecover={() => void c.recover.run()}
        onSample={(name) => void newDoc(name)}
        onTemplate={(id) => {
          const m = TEMPLATES.find((x) => x.id === id)!;
          void newDoc(undefined, { graph: structuredClone(m.graph), name: T(m.label), terrain: m.terrain });
        }}
      />
      <ProjectsDialog open={dialog === "projects"} lang={lang} onClose={closeDialog} onOpen={(f) => void openDoc(f)} onNew={(sample) => void newDoc(sample)} />
      <CommandPalette open={dialog === "palette"} onClose={() => setDialog((d) => (d === "palette" ? null : d))} commands={commands} lang={lang} />
    </DndContext>
  );
}
