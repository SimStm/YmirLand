"""The app's features: everything it can do, declared once (``ymirland/features.py``) and so reachable from the CLI,
the MCP server, the page and the other Forge apps.

The demo features below (projects of items) only show the patterns; a real app replaces the ``items`` group with its
own work and keeps the ``app``, ``projects`` and ``apps`` groups. Rules: ``knowledge/rules/features-everywhere.md``.
"""
from __future__ import annotations

import csv
import io
import json

from . import APP_NAME, PROJECT_EXT, __version__, interop
from . import project as P
from .features import FEATURES, Context, FeatureError, arr, b, feature, group, i, n, obj, s
from .home import HomeError
from .vector_sources import DEFAULT as VECTOR_DEFAULT, SOURCES as VECTOR_SOURCES

G_APP = group("app", "App and app folder", "App e pasta do app")
G_PROJECTS = group("projects", "Projects", "Projetos")
G_ITEMS = group("items", "Project notes and assets", "Notas e arquivos do projeto")
G_APPS = group("apps", "Other Forge apps", "Outros apps do Forge")

PROJECT = s("Project: its name in the app folder (projects/ or samples/), its folder, or its document file "
            f"(*{PROJECT_EXT}). Relative paths start at the app folder.",
            "Projeto: o nome dele na pasta do app (projects/ ou samples/), a pasta dele ou o arquivo do documento "
            f"(*{PROJECT_EXT}). Caminhos relativos partem da pasta do app.", minLength=1)
ITEM_ID = s("Item id (see read_project).", "Id do item (veja read_project).", minLength=1)
KIND = s("Item kind.", "Tipo do item.", enum=list(P.KINDS))
COLOR = s("Item colour.", "Cor do item.", enum=list(P.COLORS))
SIZE = n("Size, 0 to 100.", "Tamanho, de 0 a 100.", minimum=0, maximum=100)


def _items_by_id(doc: dict) -> dict[str, dict]:
    return {it["id"]: it for it in doc["items"]}


# ---- app ---------------------------------------------------------------------------------------------------------------


@feature("app_info", group=G_APP, read_only=True, example="app-info",
         title=("App information", "Informações do app"),
         summary=("Name, version, the app folder and its sub-folders, the project file extension and the number of "
                  "features.",
                  "Nome, versão, a pasta do app e as subpastas, a extensão do arquivo de projeto e o número de "
                  "features."))
def app_info(ctx: Context, args: dict) -> dict:
    return {"name": APP_NAME, "version": __version__, "project_extension": PROJECT_EXT, **ctx.home.describe(),
            "features": len(FEATURES)}


@feature("set_home", group=G_APP, positional=("path",), required=("path",), example='set-home "D:/My YmirLand"',
         title=("Change the app folder", "Trocar a pasta do app"),
         summary=("Use another folder for projects, samples and settings from now on (remembered). With copy, what "
                  "the current folder holds is copied there first. Nothing is deleted.",
                  "Usa outra pasta para projetos, exemplos e configurações daqui em diante (fica salvo). Com copy, o "
                  "conteúdo da pasta atual é copiado para lá antes. Nada é apagado."),
         params={"path": s("Full path of the new app folder; created when missing.",
                           "Caminho completo da nova pasta do app; criada se não existir.", minLength=1),
                 "copy": b("Copy the current folder's content into the new one.",
                           "Copiar o conteúdo da pasta atual para a nova.", False)})
def set_home(ctx: Context, args: dict) -> dict:
    if ctx.caller in ("mcp", "app"):
        raise FeatureError("the app folder is changed by the user (Preferences or the CLI), not by an agent", 403)
    try:
        ctx.home.move_to(args["path"], copy=bool(args.get("copy")))
    except HomeError as e:
        raise FeatureError(str(e)) from e
    return ctx.home.describe()


# ---- projects ----------------------------------------------------------------------------------------------------------


@feature("list_projects", group=G_PROJECTS, read_only=True, example="list-projects",
         title=("List projects", "Listar projetos"),
         summary=("The projects in the app folder (projects/) and, with samples, the examples (samples/).",
                  "Os projetos da pasta do app (projects/) e, com samples, os exemplos (samples/)."),
         params={"samples": b("Also list the examples.", "Listar também os exemplos.", False)})
def list_projects(ctx: Context, args: dict) -> dict:
    ctx.home.ensure()
    out = {"folder": ctx.home.projects.as_posix(), "projects": [p.summary() for p in P.find_all(ctx.home.projects)]}
    if args.get("samples"):
        out["samples"] = [p.summary() for p in P.find_all(ctx.home.samples)]
    return out


@feature("new_project", group=G_PROJECTS, positional=("name",), required=("name",),
         example='new-project "Garden" --sample welcome',
         title=("New project", "Novo projeto"),
         summary=("Create a project folder in projects/ with its document, assets/ and exports/; empty, or a copy of "
                  "an example.",
                  "Cria uma pasta de projeto em projects/ com o documento, assets/ e exports/; vazia ou cópia de um "
                  "exemplo."),
         params={"name": s("Project name (also the folder and file name).",
                           "Nome do projeto (também o nome da pasta e do arquivo).", minLength=1, maxLength=60),
                 "sample": s("Start from this example (see list_projects with samples).",
                             "Começar deste exemplo (veja list_projects com samples).")})
def new_project(ctx: Context, args: dict) -> dict:
    ctx.home.ensure()
    name = P.safe_name(args["name"])
    template = None
    if args.get("sample"):
        template = P.at(ctx.home.samples / P.safe_name(args["sample"]))
        if not template.file.is_file():
            raise FeatureError(f"no example named {args['sample']!r} (list them with list_projects --samples)", 404)
    proj, doc = P.create(ctx.home.projects / name, args["name"].strip(), template)
    return {"project": proj.summary(), "document": doc}


@feature("read_project", group=G_PROJECTS, positional=("project",), required=("project",), read_only=True,
         example="read-project Garden",
         title=("Read a project", "Ler um projeto"),
         summary=("The project's document (migrated to the current format) and where it is.",
                  "O documento do projeto (migrado para o formato atual) e onde ele está."),
         params={"project": PROJECT})
def read_project(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    return {"project": proj.summary(), "document": _plain(proj.load())}


@feature("save_project", group=G_PROJECTS, required=("document",),
         example="save-project --project Garden --document @garden.json",
         title=("Save a project", "Salvar um projeto"),
         summary=("Replace the project's document with a whole new one (validated first; nothing is written when "
                  "it is invalid). Creates the project when save_as names a new one.",
                  "Substitui o documento do projeto por um novo inteiro (validado antes; nada é gravado se for "
                  "inválido). Cria o projeto quando save_as dá um nome novo."),
         params={"project": PROJECT,
                 "document": obj("The whole document, as read_project returns it.",
                                 "O documento inteiro, como read_project devolve."),
                 "save_as": s("Save as a new project with this name instead (then project is not needed).",
                              "Salvar como um projeto novo com este nome (aí project não é preciso)."),
                 "thumbnail": b("Draw the project's pictures too (see project_thumbnail).",
                                "Desenhar também as imagens do projeto (veja project_thumbnail).", True)})
def save_project(ctx: Context, args: dict) -> dict:
    doc = args["document"]
    if args.get("save_as"):
        name = P.safe_name(args["save_as"])
        folder = ctx.home.projects / name
        if folder.exists():
            raise FeatureError(f"a project named {name!r} already exists", 409)
        proj = P.Project(folder, folder / f"{name}{PROJECT_EXT}")
        doc = {**doc, "name": args["save_as"].strip()}
    elif args.get("project"):
        proj = ctx.project(args["project"])
    else:
        raise FeatureError("give project (to overwrite it) or save_as (a new project)")
    doc = proj.save(doc)
    out = {}
    if args.get("thumbnail", True) and "graph" in doc:
        try:
            _draw(ctx, proj, doc)
        except (FeatureError, OSError, ValueError, MemoryError) as e:  # the project is saved all the same
            out["thumbnail_error"] = str(e)
    return {"project": proj.summary(), "document": _plain(doc), **out}


def _plain(doc: dict) -> dict:
    """A document without its pictures, which only take room in an answer; saving keeps the ones on file."""
    return {k: v for k, v in doc.items() if k != "preview"}


def _draw(ctx: Context, proj, doc: dict, width=None) -> dict:
    from .portrait import pictures
    made = pictures(ctx, doc, width)
    proj.set_pictures(made)
    return made


@feature("project_thumbnail", group=G_PROJECTS, positional=("project",), required=("project",),
         example="project-thumbnail Garden",
         title=("Draw the project's pictures", "Desenhar as imagens do projeto"),
         summary=("Draw the final output in 3D, always from the same place, and from above. Both are kept inside the "
                  "document, for the welcome window and the file manager, and beside it as thumbnail.jpg and "
                  "thumbnail-map.jpg.",
                  "Desenha o resultado final em 3D, sempre da mesma posição, e visto de cima. As duas imagens ficam "
                  "dentro do documento, para a tela de boas-vindas e o gerenciador de arquivos, e ao lado dele como "
                  "thumbnail.jpg e thumbnail-map.jpg."),
         params={"project": PROJECT,
                 "width": n("Ground width in metres when the terrain has none of its own.",
                            "Largura do terreno em metros quando ele não tem uma própria.", minimum=.001,
                            maximum=100000000, default=2000)})
def project_thumbnail(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    made = _draw(ctx, proj, proj.load(), args.get("width"))
    return {"project": proj.summary(), "files": {k: proj.picture(k).as_posix() for k in made}}


@feature("validate_project", group=G_PROJECTS, positional=("project",), required=("project",), read_only=True,
         example="validate-project Garden",
         title=("Validate a project", "Validar um projeto"),
         summary=("Check the document and the files it points to; lists every problem.",
                  "Confere o documento e os arquivos para os quais ele aponta; lista cada problema."),
         params={"project": PROJECT})
def validate_project(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    from .home import read_json

    data = read_json(proj.file)
    if data is None:
        return {"ok": False, "problems": [f"{proj.file.name} is not valid JSON"]}
    try:
        doc = P.migrate(data)
    except P.ProjectError as e:
        return {"ok": False, "problems": [str(e)]}
    problems = P.validate(doc)
    for k, it in enumerate(doc.get("items") or []):
        if isinstance(it, dict) and isinstance(it.get("file"), str) and not (proj.folder / it["file"]).is_file():
            problems.append(f"items[{k}].file: {it['file']} is missing")
    return {"ok": not problems, "problems": problems, "version": doc.get("version")}


@feature("export_project", group=G_PROJECTS, positional=("project",), required=("project",),
         example="export-project Garden --format csv",
         title=("Export a project", "Exportar um projeto"),
         summary=("Write the items as JSON or CSV into the project's exports/ folder (or to out).",
                  "Grava os itens em JSON ou CSV na pasta exports/ do projeto (ou em out)."),
         params={"project": PROJECT,
                 "format": s("File format.", "Formato do arquivo.", enum=["json", "csv"], default="json"),
                 "out": s("Output file instead of exports/<name>.<format>.",
                          "Arquivo de saída no lugar de exports/<nome>.<formato>.")})
def export_project(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    doc = proj.load()
    fmt = args.get("format") or "json"
    out = ctx.path(args["out"], what="out") if args.get("out") else proj.exports / f"{proj.folder.name}.{fmt}"
    out.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "json":
        out.write_text(json.dumps(doc["items"], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        buf = io.StringIO()
        cols = ["id", "name", "kind", "color", "size", "enabled", "notes", "file"]
        w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for it in doc["items"]:
            w.writerow({c: it.get(c, "") for c in cols})
        out.write_text(buf.getvalue(), encoding="utf-8")
    return {"file": out.as_posix(), "format": fmt, "items": len(doc["items"])}


# ---- items (demo) ------------------------------------------------------------------------------------------------------


@feature("add_item", group=G_ITEMS, positional=("project", "name"), required=("project", "name"),
         example='add-item Garden "Water the roses" --kind task --color green',
         title=("Add an item", "Adicionar um item"),
         summary=("Add an item to the project (a free name is used when the name is taken).",
                  "Adiciona um item ao projeto (um nome livre é usado quando o nome já existe)."),
         params={"project": PROJECT, "name": s("Item name.", "Nome do item.", minLength=1, maxLength=80),
                 "kind": KIND, "color": COLOR, "size": SIZE,
                 "notes": s("Notes.", "Notas.", maxLength=2000)})
def add_item(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    doc = proj.load()
    it = {"id": P.new_id(doc), "name": P.unique_name(doc, args["name"].strip()), "kind": args.get("kind", "note"),
          "color": args.get("color", "slate"), "size": args.get("size", 50), "enabled": True,
          "notes": args.get("notes", "")}
    doc["items"].append(it)
    proj.save(doc)
    return {"item": it, "items": len(doc["items"])}


@feature("update_item", group=G_ITEMS, positional=("project", "item"), required=("project", "item"),
         example="update-item Garden i2 --size 80 --no-enabled",
         title=("Change an item", "Alterar um item"),
         summary=("Change fields of one item; the project is not written when a value is invalid.",
                  "Altera campos de um item; o projeto não é gravado quando um valor é inválido."),
         params={"project": PROJECT, "item": ITEM_ID,
                 "name": s("New name.", "Novo nome.", minLength=1, maxLength=80), "kind": KIND, "color": COLOR,
                 "size": SIZE, "enabled": b("Enabled.", "Ativo."), "notes": s("Notes.", "Notas.", maxLength=2000)})
def update_item(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    doc = proj.load()
    it = _items_by_id(doc).get(args["item"])
    if it is None:
        raise FeatureError(f"no item {args['item']!r} in {proj.folder.name}", 404)
    for k in ("name", "kind", "color", "size", "enabled", "notes"):
        if k in args:
            it[k] = args[k].strip() if k == "name" else args[k]
    problems = P.item_problems(it)
    if problems:
        raise FeatureError("; ".join(problems))
    proj.save(doc)
    return {"item": it}


@feature("remove_items", group=G_ITEMS, positional=("project", "items"), required=("project", "items"),
         destructive=True, example="remove-items Garden i2 i3",
         title=("Remove items", "Remover itens"),
         summary=("Remove items from the project. Asset files stay in assets/.",
                  "Remove itens do projeto. Os arquivos dos assets continuam em assets/."),
         params={"project": PROJECT, "items": arr(ITEM_ID, "Ids of the items.", "Ids dos itens.", minItems=1)})
def remove_items(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    doc = proj.load()
    gone = set(args["items"])
    missing = sorted(gone - set(_items_by_id(doc)))
    if missing:
        raise FeatureError(f"no item {', '.join(missing)} in {proj.folder.name}", 404)
    doc["items"] = [it for it in doc["items"] if it["id"] not in gone]
    proj.save(doc)
    return {"removed": sorted(gone), "items": len(doc["items"])}


@feature("import_asset", group=G_ITEMS, positional=("project", "file"), required=("project", "file"),
         example='import-asset Garden "C:/Pictures/rose.png"',
         title=("Import a file", "Importar um arquivo"),
         summary=("Copy a file into the project's assets/ folder and add an asset item that points to it.",
                  "Copia um arquivo para a pasta assets/ do projeto e adiciona um item asset que aponta para ele."),
         params={"project": PROJECT, "file": s("The file to copy.", "O arquivo a copiar.", minLength=1),
                 "name": s("Item name (default: the file name).", "Nome do item (padrão: o nome do arquivo).")})
def import_asset(ctx: Context, args: dict) -> dict:
    proj = ctx.project(args["project"])
    src = ctx.path(args["file"], what="file", must_exist=True)
    doc, it = P.import_asset(proj, src, proj.load(), args.get("name"))
    proj.save(doc)
    return {"item": it, "file": (proj.folder / it["file"]).as_posix()}


# ---- other Forge apps --------------------------------------------------------------------------------------------------


def _interop(fn):
    try:
        return fn()
    except interop.InteropError as e:
        raise FeatureError(str(e) + (f"\n{e.log}" if e.log else ""), e.status) from e


@feature("list_apps", group=G_APPS, read_only=True, example="list-apps --probe",
         title=("List Forge apps", "Listar apps do Forge"),
         summary=("The other SIMSDEV Forge apps found on this computer (installed programs or source folders), how "
                  "each was found and, with probe, its version and features.",
                  "Os outros apps do SIMSDEV Forge encontrados neste computador (programas instalados ou pastas de "
                  "código), como cada um foi achado e, com probe, a versão e as features."),
         params={"probe": b("Run each app's CLI to read its version and features (slower).",
                            "Rodar a CLI de cada app para ler a versão e as features (mais lento).", False)})
def list_apps(ctx: Context, args: dict) -> dict:
    apps = interop.discover(ctx.home, do_probe=bool(args.get("probe")))
    return {"registry": interop.registry_dir().as_posix(), "linked": interop.linked(ctx.home),
            "apps": [a.public() for a in apps]}


@feature("link_app", group=G_APPS, positional=("path",), required=("path",),
         example='link-app "C:/Users/me/AppData/Local/Programs/PBrokkR"',
         title=("Link a Forge app", "Vincular um app do Forge"),
         summary=("Use the app at this path: its program folder (with <app>.exe and <app>-cli.exe), its CLI program, "
                  "or its source folder (with its .venv). Remembered in the settings.",
                  "Usa o app deste caminho: a pasta do programa (com <app>.exe e <app>-cli.exe), o programa da CLI "
                  "ou a pasta do código-fonte (com a .venv). Fica salvo nas configurações."),
         params={"path": s("Folder or program of the other app.", "Pasta ou programa do outro app.", minLength=1)})
def link_app(ctx: Context, args: dict) -> dict:
    if ctx.caller in ("mcp", "app"):
        raise FeatureError("linking apps is done by the user (Preferences or the CLI), not by an agent", 403)
    app = _interop(lambda: interop.probe(interop.recognise(args["path"])))
    if app.problem:
        raise FeatureError(app.problem, 409)
    with ctx.home.lock:
        apps = dict(interop.linked(ctx.home))
        apps[app.slug] = args["path"].strip()
        ctx.home.settings["apps"] = apps
        ctx.home.save_settings()
    return {"linked": app.public()}


@feature("unlink_app", group=G_APPS, positional=("app",), required=("app",), example="unlink-app pbrokkr",
         title=("Unlink a Forge app", "Desvincular um app do Forge"),
         summary=("Forget the path chosen for an app; it is found automatically again.",
                  "Esquece o caminho escolhido para um app; ele volta a ser encontrado automaticamente."),
         params={"app": s("The app's id (slug), e.g. pbrokkr.", "O id (slug) do app, ex.: pbrokkr.", minLength=1)})
def unlink_app(ctx: Context, args: dict) -> dict:
    if ctx.caller in ("mcp", "app"):
        raise FeatureError("linking apps is done by the user (Preferences or the CLI), not by an agent", 403)
    with ctx.home.lock:
        apps = dict(interop.linked(ctx.home))
        removed = apps.pop(args["app"].strip().lower(), None)
        ctx.home.settings["apps"] = apps
        ctx.home.save_settings()
    return {"removed": removed is not None, "linked": apps}


@feature("call_app", group=G_APPS, positional=("app",), required=("app",),
         example="call-app pbrokkr --feature list_presets",
         title=("Use another Forge app", "Usar outro app do Forge"),
         summary=("Run a feature of another Forge app (its manifest lists them) and return its JSON result; or, for "
                  "an app without the Forge app contract, run its CLI with plain arguments (argv).",
                  "Roda uma feature de outro app do Forge (o manifest dele lista as features) e devolve o resultado "
                  "JSON; ou, para um app sem o contrato de apps do Forge, roda a CLI dele com argumentos (argv)."),
         params={"app": s("The app's id (slug) or name.", "O id (slug) ou o nome do app.", minLength=1),
                 "feature": s("The feature to run.", "A feature a rodar."),
                 "arguments": obj("The feature's arguments.", "Os argumentos da feature."),
                 "argv": arr(s("One argument.", "Um argumento."), "Plain CLI arguments, instead of feature.",
                             "Argumentos da CLI, no lugar de feature."),
                 "timeout": i("Seconds to wait (default 600).", "Segundos de espera (padrão 600).", minimum=1,
                              maximum=7200)})
def call_app(ctx: Context, args: dict) -> dict:
    if not args.get("feature") and args.get("argv") is None:
        raise FeatureError("give feature (and arguments) or argv")
    app = _interop(lambda: interop.find(ctx.home, args["app"]))
    result = _interop(lambda: interop.call(app, args.get("feature"), args.get("arguments"), args.get("argv"),
                                           float(args.get("timeout") or interop.CALL_TIMEOUT)))
    return {"app": app.slug, "version": app.version, "result": result}

G_TERRAIN = group("terrain", "Terrain", "Terreno")


COLLECTION = obj("Portable terrain collection.", "Coleção portátil de terrenos.")
LIBRARY_REVISION = s("Current library revision.","Revisão atual da biblioteca.",maxLength=64)
PRESET_NAME = s("Preset name.","Nome do preset.",minLength=1,maxLength=64)


@feature("terrain_library",group=G_TERRAIN,read_only=True,example="terrain-library",
         title=("Terrain library","Biblioteca de terrenos"),
         summary=("Read the portable collection.","Lê a coleção portátil."))
def terrain_library(ctx,args):
    from .library import access
    return access(ctx.home)


@feature("import_presets",group=G_TERRAIN,required=("collection","revision"),
         example="import-presets --collection @library.json --revision 0",
         title=("Import presets","Importar presets"),
         summary=("Merge a collection without overwriting names.","Importa uma coleção sem substituir nomes."),
         params={"collection":COLLECTION,"revision":LIBRARY_REVISION})
def import_presets(ctx,args):
    from .library import access
    return access(ctx.home,incoming=args["collection"],revision=args["revision"])


@feature("remove_preset",group=G_TERRAIN,destructive=True,required=("name","revision"),
         example="remove-preset --name Fjord --revision 0",
         title=("Remove preset","Remover preset"),
         summary=("Remove one local preset.","Remove um preset local."),
         params={"name":PRESET_NAME,"revision":LIBRARY_REVISION})
def remove_preset(ctx,args):
    from .library import access
    return access(ctx.home,remove=args["name"],revision=args["revision"])


@feature("cook_preset",group=G_TERRAIN,read_only=True,required=("collection","name"),
         example="cook-preset --collection @library.json --name Fjord",
         title=("Render terrain preset","Renderizar preset de terreno"),
         summary=("Generate raster layers from a portable preset.","Gera camadas raster de um preset portátil."),
         params={"collection":COLLECTION,"name":PRESET_NAME})
def cook_preset(ctx,args):
    from .library import cook
    return cook(args["collection"],args["name"])


@feature("extension_catalog",group=G_TERRAIN,read_only=True,example="extension-catalog",
         title=("Graph extension SDK","SDK de extensões de grafo"),
         summary=("List supported operators, typed ports and extension limits.",
                  "Lista operadores aceitos, portas tipadas e limites das extensões."))
def extension_catalog(ctx,args):
    from .extensions import contract
    return contract()


@feature("create_extension",group=G_TERRAIN,read_only=True,required=("graph","name"),
         example="create-extension --graph @graph.json --name Fjord",
         title=("Create graph extension","Criar extensão de grafo"),
         summary=("Capture the selected output and its upstream group as an API v1 manifest.",
                  "Converte a saída selecionada e seus antecessores no grupo em um manifesto da API v1."),
         params={"name":s("Extension name.","Nome da extensão.",minLength=1,maxLength=48),
                 "graph":obj("Source graph.","Grafo de origem.")})
def create_extension(ctx,args):
    from .extensions import capture
    return capture(**args)


@feature("expand_extension",group=G_TERRAIN,read_only=True,required=("manifest",),
         example="expand-extension --manifest @extension.json",
         title=("Inspect or expand a graph extension","Inspecionar ou expandir uma extensão"),
         summary=("Validate an API v1 manifest and optionally append its nodes to a graph.",
                  "Valida um manifesto da API v1 e opcionalmente adiciona seus nodes a um grafo."),
         params={"manifest":obj("Extension manifest.","Manifesto da extensão."),
                 "graph":obj("Destination graph.","Grafo de destino."),
                 "bindings":obj("Input names mapped to node indices.","Entradas associadas a índices de nodes."),
                 "values":obj("Control values.","Valores dos controles.")})
def expand_extension(ctx,args):
    from .extensions import expand
    return expand(args["manifest"],args.get("graph"),args.get("bindings"),args.get("values"))


@feature("generate_terrain", group=G_TERRAIN, read_only=True, example="generate-terrain --seed 42",
         title=("Generate terrain", "Gerar terreno"),
         summary=("Create a ridged height field and a 16-bit PNG.", "Gera montanhas e um PNG de 16 bits."),
         params={"shading_width":n("Full-grid lighting width in metres.","Largura da iluminação em metros.",minimum=.001,maximum=100000000),
                 "ground":n("Ground width in metres, for slopes and stones.","Largura do terreno em metros, para encostas e pedras.",minimum=1,maximum=1000000,default=2000),
                 "samples": i("Preview grid.", "Grade da prévia.", enum=[65,129,257,513,1025,2049,4097], default=129),
                 "graph": obj("Typed graph with nodes and output. Replaces the erosion shortcut.",
                              "Grafo ordenado com nodes e output. Substitui o atalho de erosão."),
                 "seed": i("Random seed.", "Semente.", minimum=0, maximum=999999, default=42),
                 "size": i("Width in pixels.", "Largura em pixels.", enum=[257,513,1025,2049,4097,8193], default=513),
                 "relief": i("Peak in metres.", "Pico em metros.", minimum=1, maximum=9000, default=600),
                 "roughness": i("Fine detail.", "Detalhes finos.", minimum=0, maximum=100, default=60),
                 "erosion": i("Thermal passes.", "Passos térmicos.", minimum=0, maximum=30, default=4)})
def generate_terrain(ctx, args):
    from .terrain import evaluate, generate, output
    samples = args.pop("samples", 129)
    width=args.pop("shading_width",None)
    if "graph" not in args:
        args.pop("ground",None)
    if "graph" in args:
        return evaluate(render=True,samples=samples,shading_width=width,checkpoint_dir=ctx.home.path/"cache"/"erosion",**args)
    field=generate(**args)
    result=output(field,samples)
    if width:
        from .shading import preview
        result.update(preview(field,width))
    return result


@feature("checkpoint_erosion", group=G_TERRAIN, required=("graph",), example="checkpoint-erosion --graph @graph.json",
         title=("Save hydraulic state","Guardar estado hidráulico"),
         summary=("Freeze the current simulation pass.","Congela a etapa atual da simulação."),
         params={k:v for k,v in FEATURES["generate_terrain"].params.items() if k not in ("samples","shading_width")})
def checkpoint_erosion(ctx,args):
    from .checkpoints import OPS, DEFAULTS
    from .graph import validate_graph
    from .terrain import evaluate
    graph = args["graph"]
    if not validate_graph(graph):
        raise FeatureError("Invalid graph")
    node = graph["nodes"][graph["output"]]
    if node["op"] not in OPS or node.get("bypass") or node.get("hold"):
        raise FeatureError("Select an active hydraulic node")
    nodes = graph["nodes"].copy()
    phase = {k:node.get(k,v) for k,v in DEFAULTS.items()}
    nodes[graph["output"]] = {**node,"phases":[*node.get("phases",[]),phase],"hold":True}
    if not validate_graph({**graph,"nodes":nodes}):
        raise FeatureError("Checkpoint limit reached (12 passes, 240 steps per node, 480 per graph)")
    result = {}
    evaluate(**args,checkpoint_dir=ctx.home.path/"cache"/"erosion",receipt=result)
    return result


@feature("graphics_card",group=G_APP,example="graphics-card --no-use",
         title=("Graphics card","Placa de vídeo"),
         summary=("The card that runs erosion and slope simulations, and whether it is in use. Without one, or with "
                  "use false, the processor does the same work, slower.",
                  "A placa que roda as simulações de erosão e de encostas, e se está em uso. Sem placa, ou com use "
                  "false, o processador faz o mesmo trabalho, mais devagar."),
         params={"use":b("Use the card. Left out: only reports.","Usar a placa. Sem o parâmetro: só informa.")})
def graphics_card(ctx,args):
    from . import gpu
    if "use" in args:
        with ctx.home.lock:
            ctx.home.settings["gpu"]=args["use"]
            ctx.home.save_settings()
        gpu.enable(args["use"])
    else:
        ctx.home.settings  # reading them applies the saved choice
    return gpu.status()


@feature("color_ramps",group=G_TERRAIN,read_only=True,example="color-ramps",
         title=("Colour ramps","Rampas de cor"),
         summary=("Satellite colour ramps: 256 colours each (base64 RGB), with their group and names.",
                  "Rampas de cor de satélite: 256 cores cada (RGB em base64), com grupo e nomes."))
def color_ramps(ctx,args):
    from .ramps import catalogue
    return catalogue()


@feature("read_height_file",group=G_TERRAIN,read_only=True,example="read-height-file --file Hills.ter",
         title=("Read a height file","Ler arquivo de altura"),
         summary=("Read heights written by other terrain tools (.ter, .asc, .hgt, .tif, .exr, .r16, .raw, .r32, .png) into the "
                  "fields of a heightfile node: 16-bit picture and, when the file says them, metres and width. A grid "
                  "that is not square is cropped to its middle.",
                  "Lê alturas gravadas por outras ferramentas de terreno (.ter, .asc, .hgt, .tif, .exr, .r16, .raw, .r32, .png) "
                  "para os campos de um node heightfile: imagem de 16 bits e, quando o arquivo informa, metros e largura. "
                  "Uma grade que não é quadrada é cortada no meio."),
         params={"file":s("Path of the file.","Caminho do arquivo."),
                 "name":s("Name of the file, when its content is sent in data.","Nome do arquivo, quando o conteúdo vai em data.",maxLength=260),
                 "data":s("The content in base64, instead of file.","O conteúdo em base64, no lugar de file.")})
def read_height_file(ctx,args):
    import base64
    from .height_files import node
    if args.get("file"):
        path=ctx.path(args["file"],what="file",must_exist=True)
        if path.stat().st_size>256*1024*1024:
            raise FeatureError("the file is too large (256 MB)")
        return node(path.name,path.read_bytes())
    if not args.get("name") or not args.get("data"):
        raise FeatureError("give file, or name and data")
    try:
        data=base64.b64decode(args["data"],validate=True)
    except ValueError:
        raise FeatureError("data must be base64") from None
    return node(args["name"],data)


@feature("find_address", group=G_TERRAIN, required=("query",), example='find-address --query "Curitiba"',
         title=("Find address", "Buscar endereço"),
         summary=("Manual place lookup via Nominatim. No automation.", "Busca manual pelo Nominatim. Sem automação."),
         params={"query": s("Public place or address.", "Local público ou endereço.", minLength=3, maxLength=180)})
def find_address(ctx, args):
    from .geography import search
    if ctx.caller in ("mcp", "app"):
        raise FeatureError("Manual address lookup only", 403)
    return search(ctx, **args)


ELEVATION_IDS = ["terrarium","copernicus","usgs3dep","ahn","ign","nrw","bavaria","maptiler","opentopography"]
IMAGERY_IDS = ["eox","sentinel2","naip","pdok","ign_ortho","nrw_dop","bavaria_dop","geosampa","maptiler"]
ELEVATION_RESERVE, IMAGERY_RESERVE = ["terrarium","copernicus"], ["eox","sentinel2"]  # the world without a key


def source_id(ids, en, pt, **kw):
    """A built-in source id, or custom:<id> of one the user added (list_sources)."""
    return s(en+" custom:<id>: a source you added (see list_sources).", pt+" custom:<id>: uma fonte que você adicionou (veja list_sources).",
             pattern="^("+"|".join(ids)+"|custom:[a-z0-9-]{1,60})$", **{"x-values":ids}, **kw)


@feature("extract_area", group=G_TERRAIN, cancellable=True, required=("south", "west", "north", "east"),
         example="extract-area --south -23.56 --west -46.64 --north -23.54 --east -46.62",
         title=("Extract area", "Extrair região"),
         summary=("Request a bounded DEM and image.", "Consulta relevo e imagem de uma região limitada."),
         params={**{key: n(key + " in degrees.", label + " em graus.") for key, label in
                    zip(("south","west","north","east"), ("Sul","Oeste","Norte","Leste"))},
                 "zoom": i("Tile zoom (Terrarium up to 15, MapTiler and OpenTopography 14, Copernicus 14, USGS 3DEP, AHN, IGN, NRW and Bavaria 17).",
                           "Zoom dos blocos (Terrarium até 15, MapTiler e OpenTopography 14, Copernicus 14, USGS 3DEP, AHN, IGN, NRW e Baviera 17).",
                           minimum=1, maximum=17, default=12),
                 "vectors": b("Include OSM geometry and city.json in local metres.", "Incluir geometria do OSM e city.json em metros locais.", False),
                 "land": b("Also what covers the ground (water, sand, soil, rock, snow, grass, shrubs, trees, crops, buildings, wetland), from ESA WorldCover.",
                          "Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover.", False),
                 "forest_spacing": i("Forest grid in metres (0 off, minimum 8).", "Grade florestal em metros (0 desliga, mínimo 8).", minimum=0, maximum=100, default=0),
                 "photo_trees": b("With vectors and an aerial photo: also place the trees seen in the photo (an estimate, up to 4000).",
                                  "Com vetores e foto aérea: também colocar as árvores vistas na foto (estimativa, até 4000).", False),
                 "bare_ground": b("With vectors: take out the false hills that tall buildings leave in relief measured from above "
                                  "(Copernicus, and Terrarium where its survey saw the roofs). Bare-ground models are not touched.",
                                  "Com vetores: tirar os morros falsos que prédios altos deixam no relevo medido de cima "
                                  "(Copernicus, e Terrarium onde a medição pegou os telhados). Modelos do solo limpo não mudam.", True),
                 "compare_relief": b("Compare another elevation source with Terrarium over the same area. relief_check in the "
                                     "metadata says whether they differ.",
                                     "Comparar outra fonte de relevo com o Terrarium na mesma região. relief_check nos "
                                     "metadados diz se elas destoam.", True),
                 "fallback": b("Allow private.coffee.", "Permitir private.coffee.", True),
                 "elevation": source_id(ELEVATION_IDS,"Elevation source. terrarium (world, ~30 m), usgs3dep (United States, lidar 1-10 m) , ahn (Netherlands, lidar 0.5 m) , ign (France, RGE ALTI 1-5 m), nrw (North Rhine-Westphalia, DGM1 1 m), bavaria (Bavaria, DGM1 1 m, Terrarium past the border) and copernicus (world, Copernicus DEM GLO-30, a surface model with tree crowns and buildings) need no key; the others use a saved key (see list_keys).",
                                "Fonte do relevo. terrarium (mundo, ~30 m), usgs3dep (Estados Unidos, lidar de 1 a 10 m) , ahn (Países Baixos, lidar de 0,5 m) , ign (França, RGE ALTI de 1 a 5 m), nrw (Renânia do Norte-Vestfália, DGM1 de 1 m), bavaria (Baviera, DGM1 de 1 m, Terrarium além da fronteira) e copernicus (mundo, Copernicus DEM GLO-30, modelo de superfície, com copas e prédios) não precisam de chave; as outras usam uma chave salva (veja list_keys).",
                                default="terrarium"),
                 "elevation_fallbacks": arr(source_id(ELEVATION_IDS,"",""),
                                            "Elevation sources asked in order when the main one fails; an empty list means none. "
                                            "elevation_failures in the metadata says what failed.",
                                            "Fontes de relevo consultadas em ordem quando a principal falha; lista vazia "
                                            "significa nenhuma. elevation_failures nos metadados diz o que falhou.",
                                            maxItems=8,default=ELEVATION_RESERVE),
                 "imagery": source_id(IMAGERY_IDS,"Image source. eox (world, Sentinel-2 ~10 m, a cloudless mosaic of 2016), sentinel2 (world, one recent Sentinel-2 scene, ~10 m) and the aerial photos naip (United States), pdok (Netherlands), ign_ortho (France), nrw_dop (North Rhine-Westphalia), bavaria_dop (Bavaria) and geosampa (city of São Paulo, CC BY-SA: share alike), 0.1-1 m, need no key (Sentinel-2 fills in past their border); maptiler uses a saved key.",
                              "Fonte da imagem. eox (mundo, Sentinel-2 ~10 m, mosaico sem nuvens de 2016), sentinel2 (mundo, uma cena recente do Sentinel-2, ~10 m) e as fotos aéreas naip (Estados Unidos), pdok (Países Baixos), ign_ortho (França), nrw_dop (Renânia do Norte-Vestfália), bavaria_dop (Baviera) e geosampa (cidade de São Paulo, CC BY-SA: compartilhar igual), de 0,1 a 1 m, não precisam de chave (o Sentinel-2 completa além da fronteira); maptiler usa uma chave salva.",
                              default="eox"),
                 "imagery_fallbacks": arr(source_id(IMAGERY_IDS,"",""),
                                          "Image sources asked in order when the main one fails; an empty list means none. "
                                          "imagery_failures in the metadata says what failed.",
                                          "Fontes de imagem consultadas em ordem quando a principal falha; lista vazia significa "
                                          "nenhuma. imagery_failures nos metadados diz o que falhou.",
                                          maxItems=8,default=IMAGERY_RESERVE),
                 "imagery_detail": i("Extra image zoom levels over the elevation zoom (each doubles the texture side).",
                                     "Níveis extras de zoom da imagem sobre o do relevo (cada um dobra o lado da textura).",
                                     minimum=0,maximum=3,default=0),
                 "buildings": s("Building source with vectors. osm+overture adds Overture Maps buildings missing from OSM "
                                "(no key) and fills missing heights and roofs.",
                                "Fonte dos prédios com vetores. osm+overture acrescenta prédios do Overture Maps que faltam "
                                "no OSM (sem chave) e completa alturas e telhados.",
                                enum=["osm","osm+overture"],default="osm"),
                 "vector_sources": arr({"type":"string","enum":list(VECTOR_SOURCES)},
                                       "Sources of buildings, roads, water and land with vectors, in order: each one is used only "
                                       "when the ones before it fail; a single id means no fallback. osm: Overpass, then the OSM "
                                       "API. overture: Overture Maps GeoParquet read with DuckDB (no key; no lane counts).",
                                       "Fontes dos prédios, ruas, água e uso do solo com vetores, em ordem: cada uma só é usada "
                                       "quando as anteriores falham; um id só significa sem reserva. osm: Overpass e depois a API "
                                       "do OSM. overture: GeoParquet do Overture Maps lido com DuckDB (sem chave; sem número de "
                                       "faixas).",
                                       minItems=1,default=VECTOR_DEFAULT)})
def extract_area(ctx, args):
    from .geography import extract
    return extract(ctx, **{"elevation_fallbacks": ELEVATION_RESERVE, "imagery_fallbacks": IMAGERY_RESERVE,
                          "compare_relief": True, **args})


G_REGION_AREA = {key: n(key + " in degrees.", label + " em graus.") for key, label in
                 zip(("south","west","north","east"), ("Sul","Oeste","Norte","Leste"))}
REGION = s("Region id from list_regions.", "Id da região em list_regions.", pattern="^[a-z0-9-]{1,80}$")
REGION_PARAMS = {**G_REGION_AREA,
                 "spacing": n("Metres between samples, at most. The map zoom that gives this or finer is used.",
                              "Metros entre as amostras, no máximo. É usado o zoom do mapa que dá isso ou mais fino.",
                              minimum=.25, maximum=1000, default=20),
                 "elevation": source_id(ELEVATION_IDS,"Elevation source, as in extract_area. Terrarium fills the pieces it does not reach.",
                                        "Fonte do relevo, como em extract_area. O Terrarium completa os pedaços que ela não alcança.",
                                        default="terrarium"),
                 "imagery": source_id(IMAGERY_IDS,"Image source, as in extract_area. eox fills the pieces it does not reach.",
                                      "Fonte da imagem, como em extract_area. O eox completa os pedaços que ela não alcança.",default="eox"),
                 "imagery_detail": FEATURES["extract_area"].params["imagery_detail"],
                 "content": s("What comes over the relief: none; highways (motorway and trunk); arterials (also primary); "
                              "main_roads (motorway to tertiary); streets (every street, without the service ways of car "
                              "parks and alleys); roads (every street); everything (also buildings, water and land use).",
                              "O que vem sobre o relevo: none (nada); highways (rodovias); arterials (também as vias "
                              "primárias); main_roads (de rodovia a terciária); streets (todas as ruas, sem as de serviço de "
                              "estacionamentos e becos); roads (todas as ruas); everything (também prédios, água e uso do solo).",
                              enum=["none","highways","arterials","main_roads","streets","roads","everything"], default="main_roads"),
                 "min_road_width": n("Roads narrower than this many metres stay out. Most have no width on the map: theirs is "
                                     "guessed from the lanes or the class. Zero keeps all.",
                                     "Ruas mais estreitas que isto, em metros, ficam de fora. A maioria não tem largura no mapa: "
                                     "a dela é estimada pelas faixas ou pela classe. Zero mantém todas.",
                                     minimum=0, maximum=30, default=0),
                 "at_once": i("Pieces asked for at the same time, of relief, picture and roads (roads: at most 12). More is faster, "
                              "but can bring more errors.",
                              "Pedaços pedidos ao mesmo tempo, de relevo, imagem e ruas (ruas: no máximo 12). Mais é mais "
                              "rápido, mas pode trazer mais erros.", minimum=1, maximum=50, default=5)}


@feature("plan_region", group=G_TERRAIN, read_only=True, required=("south","west","north","east"),
         example="plan-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep",
         title=("Plan a large region", "Planejar região grande"),
         summary=("What a large area will take before it starts: samples, pieces, download, disk and time, and the Unity "
                  "tiles that suit it. Nothing is downloaded.",
                  "O que uma área grande vai exigir antes de começar: amostras, pedaços, download, disco e tempo, e os blocos "
                  "da Unity que combinam com ela. Nada é baixado."),
         params=REGION_PARAMS)
def plan_region(ctx, args):
    from .region import plan
    return plan(ctx, **args)


@feature("import_region", group=G_TERRAIN, cancellable=True, required=("south","west","north","east"),
         example='import-region --south 21.2 --west -158.32 --north 21.75 --east -157.62 --spacing 20 --elevation usgs3dep --name Oahu',
         title=("Import a large region", "Importar região grande"),
         summary=("Bring an area of tens of kilometres in pieces, up to 65,537 samples a side, and keep it in the app "
                  "folder. After a failure or a cancel, the same request continues where it stopped.",
                  "Traz uma área de dezenas de quilômetros em pedaços, com até 65.537 amostras por lado, e guarda na "
                  "pasta do app. Depois de uma falha ou de um cancelamento, o mesmo pedido continua de onde parou."),
         params={**REGION_PARAMS, "name": s("Name of the region.", "Nome da região.", minLength=1, maxLength=60, default="Region"),
                 "vector_sources": arr({"type":"string","enum":["overture","osm"]},
                                       "Sources of roads and buildings, in order. osm is asked only for everything in up to 4 "
                                       "cells of 0.1 degree: its public servers are not for long lists.",
                                       "Fontes de ruas e prédios, em ordem. osm só é consultado para everything em até 4 células "
                                       "de 0,1 grau: os servidores públicos dele não são para listas longas.",
                                       minItems=1, default=["overture","osm"]),
                 "tries": i("Times a piece is asked for before it counts as failed. Many tries can make the provider of the "
                            "data block the IP address for a while.",
                            "Vezes que um pedaço é pedido antes de contar como falha. Muitas tentativas podem fazer o provedor "
                            "dos dados bloquear o IP por um tempo.", minimum=1, maximum=20, default=3),
                 "confirmed": b("Go on although the roads take more than 64 requests to a public server. plan_region says how many "
                                "(cells) and about how long (cells_seconds). Ask the person first.",
                                "Continuar mesmo que as ruas exijam mais de 64 consultas a um servidor público. plan_region diz "
                                "quantas (cells) e quanto demora (cells_seconds). Pergunte antes à pessoa.", False)})
def import_region(ctx, args):
    from .region import imported
    return imported(ctx, **args)


@feature("list_regions", group=G_TERRAIN, read_only=True, example="list-regions",
         title=("Large regions", "Regiões grandes"),
         summary=("Regions in the app folder: size on disk, progress, and what failed.",
                  "Regiões na pasta do app: tamanho em disco, progresso e o que falhou."))
def list_regions(ctx, args):
    from .region import listing
    return {"regions": listing(ctx)}


@feature("read_region", group=G_TERRAIN, read_only=True, required=("region",), positional=("region",),
         example="read-region oahu-1a2b3c4d5e",
         title=("Read a region", "Ler região"),
         summary=("A complete region reduced to a picture of heights and a photo, for a height node or a preview.",
                  "Uma região completa reduzida a uma imagem de alturas e uma foto, para um node de altura ou uma prévia."),
         params={"region": REGION, "side": i("Samples a side.", "Amostras por lado.", enum=[257,513,1025,2049], default=1025),
                 "land": b("Also what covers the ground (water, sand, soil, rock, snow, grass, shrubs, trees, crops, buildings, wetland), from ESA WorldCover.",
                          "Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover.", False)})
def read_region(ctx, args):
    from .region import preview
    return preview(ctx, args["region"], args.get("side", 1025), args.get("land", False))


@feature("export_region", group=G_TERRAIN, cancellable=True, required=("region",), positional=("region",),
         example="export-region oahu-1a2b3c4d5e --tiles 16 --tile-resolution 513",
         title=("Export a region to Unity", "Exportar região para a Unity"),
         summary=("Unity tiles straight from the measured samples of a region, with its roads, one tile in memory at a time.",
                  "Blocos da Unity direto das amostras medidas de uma região, com as ruas dela, um bloco por vez na memória."),
         params={"region": REGION,
                 "tiles": i("Unity tiles per axis. Zero uses the suggestion.", "Blocos Unity por eixo. Zero usa a sugestão.",
                            enum=[0,1,2,4,8,16], default=0),
                 "tile_resolution": i("Samples per Unity tile side. Zero selects automatically.",
                                      "Amostras por lado de cada bloco Unity. Zero seleciona automaticamente.",
                                      enum=[0,33,65,129,257,513,1025,2049,4097], default=0),
                 "packed": b("One ZIP. Off: a folder, which needs no unpacking.", "Um ZIP. Desligado: uma pasta, que não precisa ser descompactada.", True),
                 "land": b("Also what covers the ground (water, sand, soil, rock, snow, grass, shrubs, trees, crops, buildings, wetland), from ESA WorldCover.",
                          "Também o que cobre o chão (água, areia, solo, rocha, neve, grama, arbustos, árvores, plantação, construções, área alagada), do ESA WorldCover.", True),
                 "out": s("Folder for the package. Default: exports, inside the region.", "Pasta do pacote. Padrão: exports, dentro da região.")})
def export_region(ctx, args):
    from .region import export
    return export(ctx, args["region"], **{k: v for k, v in args.items() if k != "region"})


@feature("delete_region", group=G_TERRAIN, destructive=True, required=("region",), positional=("region",),
         example="delete-region oahu-1a2b3c4d5e",
         title=("Delete a region", "Apagar região"),
         summary=("Delete a region and its packages from the app folder. Projects made from it stay.",
                  "Apaga uma região e os pacotes dela da pasta do app. Os projetos feitos com ela continuam."),
         params={"region": REGION})
def delete_region(ctx, args):
    from .region import delete
    return delete(ctx, args["region"])


@feature("area_sources", group=G_TERRAIN, read_only=True, required=("south", "west", "north", "east"),
         example="area-sources --south 48.13 --west 11.55 --north 48.15 --east 11.60",
         title=("Sources for an area", "Fontes para uma região"),
         summary=("Elevation and image sources, which of them cannot cover the area (no network: country boxes), the "
                  "highest zoom and whether a key is needed and saved.",
                  "Fontes de relevo e imagem, quais não podem cobrir a região (sem rede: caixas dos países), o zoom "
                  "máximo e se precisam de chave e se ela está salva."),
         params={key: n(key + " in degrees.", label + " em graus.") for key, label in
                 zip(("south","west","north","east"), ("Sul","Oeste","Norte","Leste"))})
def area_sources(ctx, args):
    from .geography import area_sources as find
    return find(ctx, **args)


@feature("land_area", group=G_TERRAIN, read_only=True, required=("south", "west", "north", "east"),
         example="land-area --south 21.2 --west=-158.3 --north 21.8 --east=-157.6",
         title=("Land in an area", "Terra em uma região"),
         summary=("How many km² of an area are land and how many are water, measured on ESA WorldCover (10 m) before "
                  "importing anything.",
                  "Quantos km² de uma região são terra e quantos são água, medidos no ESA WorldCover (10 m) antes de "
                  "importar."),
         params={key: n(key + " in degrees.", label + " em graus.") for key, label in
                 zip(("south","west","north","east"), ("Sul","Oeste","Norte","Leste"))})
def land_area(ctx, args):
    from .landcover import land_area as measure
    return measure(ctx, **args)


SOURCE = s("Id of a source you added, such as custom:my-city.", "Id de uma fonte que você adicionou, como custom:minha-cidade.",
           pattern="^custom:[a-z0-9-]{1,60}$")
PLACE = {"lat": n("Latitude of the test.", "Latitude do teste.", minimum=-85, maximum=85, default=0),
         "lon": n("Longitude of the test.", "Longitude do teste.", minimum=-180, maximum=180, default=0)}


@feature("list_sources", group=G_APP, read_only=True, example="list-sources",
         title=("Your map sources", "Suas fontes de mapa"),
         summary=("Map services you added for imagery or elevation. Keys are never shown.",
                  "Serviços de mapa que você adicionou para imagem ou relevo. As chaves nunca aparecem."))
def list_sources(ctx, args):
    from . import custom_sources
    return {"sources": custom_sources.describe(ctx)}


@feature("add_source", group=G_APP, required=("name","kind","service","url","credit","rights"), positional=("name",),
         example='add-source "My city" --kind imagery --service wms --url https://example.org/wms --layer ortho --credit "City of Example, CC BY 4.0" --rights --lat -23.5 --lon -46.6',
         title=("Add map source", "Adicionar fonte de mapa"),
         summary=("Add a public XYZ or WMS service as a source of Extract area, after asking it for one tile. You confirm that "
                  "its terms allow downloading and exporting the data. Not available to MCP or other apps.",
                  "Adiciona um serviço público XYZ ou WMS como fonte de Extrair região, depois de pedir um bloco a ele. Você "
                  "confirma que os termos dele permitem baixar e exportar os dados. Não disponível para MCP nem outros apps."),
         params={"name":s("Name shown in the lists.","Nome mostrado nas listas.",minLength=1,maxLength=60),
                 "kind":s("What it gives.","O que ela fornece.",enum=["imagery","elevation"]),
                 "service":s("xyz (tiles) or wms.","xyz (blocos) ou wms.",enum=["xyz","wms"]),
                 "url":s("xyz: the address with {z}, {x}, {y} (or {-y}). wms: the address of the service. {key} stands for the key.",
                         "xyz: o endereço com {z}, {x}, {y} (ou {-y}). wms: o endereço do serviço. {key} fica no lugar da chave.",
                         minLength=8,maxLength=2000),
                 "credit":s("Credit line its licence asks for; it goes with every area.","Crédito que a licença pede; acompanha cada região.",minLength=1,maxLength=300),
                 "rights":b("You confirm that the terms allow downloading and exporting.","Você confirma que os termos permitem baixar e exportar."),
                 "key":s("Key of the service, kept sealed.","Chave do serviço, guardada protegida.",maxLength=400),
                 "layer":s("wms: name of the layer.","wms: nome da camada.",maxLength=200),
                 "version":s("wms: protocol version.","wms: versão do protocolo.",enum=["1.3.0","1.1.1"],default="1.3.0"),
                 "format":s("wms: image format. Default image/jpeg, or image/tiff with heights in metres for elevation.",
                            "wms: formato da imagem. Padrão image/jpeg, ou image/tiff com alturas em metros para relevo.",
                            enum=["image/jpeg","image/png","image/tiff","image/geotiff"]),
                 "encoding":s("xyz elevation: how the colours hold metres.","relevo xyz: como as cores guardam os metros.",
                              enum=["terrarium","terrain_rgb"],default="terrarium"),
                 "max_zoom":i("Deepest zoom of the service. Default 18 for imagery, 14 for elevation.",
                              "Zoom máximo do serviço. Padrão 18 para imagem, 14 para relevo.",minimum=1,maximum=22),
                 **PLACE,
                 "test":b("Ask for one tile before saving.","Pedir um bloco antes de salvar.",True)})
def add_source(ctx, args):
    from . import custom_sources
    if ctx.caller in ("mcp", "app"):
        raise FeatureError("Only a person can add a source: it asks to confirm the terms of the service", 403)
    return custom_sources.add(ctx, **args)


@feature("test_source", group=G_APP, required=("source",), positional=("source",),
         example="test-source custom:my-city --lat -23.5 --lon -46.6",
         title=("Test map source", "Testar fonte de mapa"),
         summary=("Ask a source you added for one tile at a place.", "Pede a uma fonte que você adicionou um bloco de um lugar."),
         params={"source":SOURCE,**PLACE})
def test_source(ctx, args):
    from . import custom_sources
    return custom_sources.test(ctx, args["source"], args.get("lat", 0), args.get("lon", 0))


@feature("remove_source", group=G_APP, required=("source",), positional=("source",), destructive=True,
         example="remove-source custom:my-city",
         title=("Remove map source", "Remover fonte de mapa"),
         summary=("Forget a source you added and its key. Areas already made from it stay.",
                  "Esquece uma fonte que você adicionou e a chave dela. As regiões já feitas com ela continuam."),
         params={"source":SOURCE})
def remove_source(ctx, args):
    from . import custom_sources
    return custom_sources.remove(ctx, args["source"])


PROVIDER = s("Provider of the key.", "Provedor da chave.", enum=["maptiler","opentopography","openrouter"])


@feature("list_keys", group=G_APP, read_only=True, example="list-keys",
         title=("API keys", "Chaves de API"),
         summary=("Optional providers, whether a key is saved (masked, never the key), and the last test result.",
                  "Provedores opcionais, se há chave salva (mascarada, nunca a chave) e o resultado do último teste."))
def list_keys(ctx, args):
    from . import keys
    return {"keys": keys.describe(ctx)}


@feature("geography_cache", group=G_APP, example="geography-cache --clear",
         title=("Download cache", "Cache de downloads"),
         summary=("Size of the cache of map and elevation downloads (<app folder>/cache/geography, kept under 2 GB, "
                  "oldest first out); clear empties it.",
                  "Tamanho do cache de downloads de mapas e relevo (<pasta do app>/cache/geography, mantido abaixo de "
                  "2 GB, saindo os mais antigos); clear esvazia."),
         params={"clear":b("Delete every cached download.","Apagar todos os downloads em cache.",False)})
def geography_cache(ctx, args):
    from . import geography
    if args.get("clear"):
        return geography.prune_cache(ctx, 0)
    files = geography.cache_files(ctx)
    return {"files": len(files), "bytes": sum(size for _, size, _ in files), "removed": 0, "freed": 0,
            "limit": geography.CACHE_LIMIT}


@feature("save_key", group=G_APP, required=("provider","key"), positional=("provider",),
         example="save-key maptiler --key YOUR_KEY",
         title=("Save API key", "Salvar chave de API"),
         summary=("Test a key with its provider and save it, sealed for this Windows user. A refused key is not saved.",
                  "Testa a chave com o provedor e salva, protegida para este usuário do Windows. Chave recusada não é salva."),
         params={"provider":PROVIDER,"key":s("The key.","A chave.",minLength=8,maxLength=400),
                 "test":b("Test with the provider before saving.","Testar com o provedor antes de salvar.",True)})
def save_key(ctx, args):
    from . import keys
    return keys.save(ctx, args["provider"], args["key"], args.get("test", True))


@feature("test_key", group=G_APP, required=("provider",), positional=("provider",), example="test-key maptiler",
         title=("Test API key", "Testar chave de API"),
         summary=("Ask the provider whether the saved key still works.", "Pergunta ao provedor se a chave salva ainda vale."),
         params={"provider":PROVIDER})
def test_key(ctx, args):
    from . import keys
    return keys.test(ctx, args["provider"])


@feature("generate_texture", group=G_APP, required=("name","subject"), positional=("name",),
         example='generate-texture road_cobblestone --subject "grey granite setts, wet"',
         title=("Generate texture", "Gerar textura"),
         summary=("Ask OpenRouter (your saved key, billed to your account) for a material photo; save it tileable, with "
                  "a normal map, in textures/<name>/ of the app folder: the folder the Unity city importer reads.",
                  "Pede ao OpenRouter (sua chave salva, cobrado na sua conta) a foto de um material; salva sem emendas, "
                  "com mapa de normais, em textures/<nome>/ da pasta do app: a pasta que o importador de cidades da Unity lê."),
         params={"name":s("Texture key, such as facade_brick_red or road_asphalt_new.","Nome da textura, como facade_brick_red ou road_asphalt_new.",
                          minLength=1,maxLength=64),
                 "subject":s("What the material looks like.","Como o material é.",minLength=3,maxLength=600),
                 "model":s("OpenRouter image model.","Modelo de imagem do OpenRouter.",default="google/gemini-3.1-flash-image"),
                 "size":i("Side in pixels.","Lado em pixels.",enum=[512,1024,2048],default=1024),
                 "normal":b("Also derive a normal map.","Gerar também o mapa de normais.",True)})
def generate_texture(ctx, args):
    from .ai_textures import generate
    return generate(ctx, args["name"], args["subject"], args.get("model","google/gemini-3.1-flash-image"),
                    args.get("size",1024), args.get("normal",True))


@feature("delete_key", group=G_APP, required=("provider",), positional=("provider",), destructive=True,
         example="delete-key maptiler",
         title=("Remove API key", "Remover chave de API"),
         summary=("Forget the saved key of a provider.", "Esquece a chave salva de um provedor."),
         params={"provider":PROVIDER})
def delete_key(ctx, args):
    from . import keys
    return keys.delete(ctx, args["provider"])


@feature("build_terrain", group=G_TERRAIN, required=("project",), positional=("project",),
         example="build-terrain Fjord --profile full",
         title=("Build terrain package", "Gerar pacote do terreno"),
         summary=("Export the selected graph output as a ZIP.", "Exporta a saída selecionada do grafo em ZIP."),
         params={"project":PROJECT,"profile":s("Build profile.","Perfil.",enum=["draft","full"],default="full"),
                 "target":s("Engine package.","Pacote para engine.",enum=["generic","unreal","houdini","both"],default="generic"),
                 "tile_resolution":i("Samples per Unity tile side. Zero selects automatically.",
                               "Amostras por lado de cada bloco Unity. Zero seleciona automaticamente.",
                               enum=[0,33,65,129,257,513,1025,2049,4097],default=0),
                 "detail":i("Procedural detail in refined Unity grids (percent).",
                            "Detalhe procedural nas grades Unity refinadas (%).",minimum=0,maximum=100,default=0),
                 "tiles":i("Unity tiles per axis. Zero disables tiles.","Blocos Unity por eixo. Zero desativa.",
                           enum=[0,1,2,4,8,16],default=0),
                 "vertical":i("Landscape vertical half-range in metres.","Semiamplitude vertical em metros.",
                              minimum=1,maximum=100000,default=2048),
                 "formats":arr(s("Format.","Formato.",enum=["exr","tiff","glb"]),
                               "More files: exr and tiff (heights and masks as 32-bit floats), glb (mesh with its material).",
                               "Mais arquivos: exr e tiff (alturas e máscaras em 32 bits), glb (malha com o material)."),
                 "tolerance":n("Adaptive mesh error target in metres. Zero keeps a uniform grid.",
                               "Meta de erro da malha em metros. Zero mantém a grade uniforme.",
                               minimum=0,maximum=10000,default=0),
                 "width":n("Width in metres.","Largura em metros.",minimum=1,maximum=1000000,default=2000),
                 "extent":arr(n("Fraction.","Fração.",minimum=0,maximum=1),
                              "Left, top, side fractions.","Frações de esquerda, topo e lado.",minItems=3,maxItems=3)})
def build_terrain(ctx,args):
    return _build(ctx,args)


def _build(ctx,args,queued=None):
    import time
    import zipfile
    from . import history
    from .home import write_json
    import tempfile
    from pathlib import Path
    from .build_cost import estimate
    from .build_worker import run_worker
    proj=ctx.project(args["project"])
    options={k:v for k,v in args.items() if k!="project"}
    identity=history.key() if queued is None else queued["id"]
    report={"id":identity,"time":P.now(),"options":options,"status":"failed","stage":"load"}
    log=history.directory(proj,"builds")/(identity+".json")
    start=time.perf_counter()
    try:
        document=proj.load() if queued is None else queued["document"]
        report.update(nodes=len(document.get("graph",{}).get("nodes",[])),stage="evaluate")
        memory=estimate(document,options)
        report["memory"]=memory
        dest=ctx.path(str(proj.exports / ("terrain-"+identity+".zip")))
        dest.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as scratch:
            temp=Path(scratch)/"package.zip"
            measured=run_worker(document,options,temp)
            memory["measured_peak_bytes"]=measured
            if measured:
                memory["error_percent"]=round(100*(memory["estimated_peak_bytes"]/measured-1),1)
            report["stage"]="package"
            with zipfile.ZipFile(temp) as archive:
                manifest=json.loads(archive.read("manifest.json"))
            report.update(mesh=manifest.get("mesh"),profile=manifest["report"],stage="write")
            length=temp.stat().st_size
            temp.replace(dest)
        report.update(status="ok",file=dest.name,stage="done",bytes=length)
        return {"file":dest.as_posix(),"bytes":length,"mesh":report["mesh"],"report":log.as_posix(),"memory":memory}
    except Exception as error:
        report["error"]=str(error)[:500]
        raise
    finally:
        report["seconds"]=round(time.perf_counter()-start,6)
        write_json(log,report)


@feature("estimate_build",group=G_TERRAIN,read_only=True,example="estimate-build --size 1025",
         title=("Estimate build memory","Estimar memória da exportação"),
         summary=("Predict peak memory of the export process in bytes.","Prevê o pico de memória do processo em bytes."),
         params={**{k:v for k,v in FEATURES["generate_terrain"].params.items() if k not in ("samples","shading_width")},
                 **{k:v for k,v in FEATURES["build_terrain"].params.items() if k!="project"}})
def estimate_build(ctx,args):
    from .build_cost import estimate
    return estimate({"graph":args.get("graph"),"terrain":args},args)


@feature("enqueue_build",group=G_TERRAIN,required=("project",),positional=("project",),
         example="enqueue-build Fjord --profile draft",
         title=("Queue build","Adicionar à fila"),
         summary=("Queue the saved project with its own settings.","Enfileira o projeto salvo com suas configurações."),
         params=FEATURES["build_terrain"].params)
def enqueue_build(ctx,args):
    from . import history
    from .home import write_json
    proj=ctx.project(args["project"])
    folder=history.directory(proj,"queue")
    doc=proj.load()
    identity=history.key()
    options={k:v for k,v in args.items() if k!="project"}
    nodes=doc.get("graph",{}).get("nodes",[])
    from .build_cost import estimate
    entry={"id":identity,"time":P.now(),"options":options,"memory":estimate(doc,options),
           "output":nodes[doc["graph"]["output"]]["op"] if nodes else "ridges",
           "size":257 if options.get("profile")=="draft" else doc.get("terrain",{}).get("size",513)}
    write_json(folder/(identity+".job"),{"id":identity,"document":doc,"options":options})
    write_json(folder/(identity+".json"),entry)
    return entry


@feature("process_build",group=G_TERRAIN,required=("project","job"),positional=("project","job"),
         example="process-build Fjord 1790000000000000000-123456789abc",
         title=("Run or cancel queued build","Executar ou cancelar exportação"),
         summary=("Claim one pending job by ID. Cancel removes only this queue entry.",
                  "Reserva uma tarefa pendente pelo ID. Cancelar remove somente essa entrada."),
         params={"project":PROJECT,"job":s("Queued job identifier.","Identificador na fila."),
                 "action":s("Action.","Ação.",enum=["run","cancel"],default="run")})
def process_build(ctx,args):
    import re
    from . import history
    from .features import schema_problems
    from .home import read_json
    proj=ctx.project(args["project"])
    folder=history.directory(proj,"queue")
    identity=args["job"]
    if not re.fullmatch(r"[0-9]+-[a-f0-9]{12}",identity):
        raise FeatureError("Invalid job identifier")
    path=folder/(identity+".job")
    claim=folder/(identity+".working")
    summary=folder/(identity+".json")
    if path.is_symlink() or not path.is_file() or claim.exists():
        raise FeatureError("Job unavailable",409)
    try:
        path.rename(claim)
    except FileNotFoundError:
        raise FeatureError("Job already claimed",409) from None
    consumed=False
    try:
        if args.get("action")=="cancel":
            consumed=True
            return {"cancelled":identity}
        job=read_json(claim)
        if not isinstance(job,dict) or job.get("id")!=identity or not isinstance(job.get("options"),dict):
            raise FeatureError("Invalid job")
        settings={**job["options"],"project":args["project"]}
        if schema_problems(settings,FEATURES["build_terrain"].input_schema()) or P.validate(job.get("document")):
            raise FeatureError("Invalid build settings or document")
        result=_build(ctx,settings,queued=job)
        consumed=True
        return result
    except Exception:
        claim.rename(path)
        raise
    finally:
        if consumed:
            summary.unlink(missing_ok=True)
            claim.unlink()


@feature("project_history", group=G_PROJECTS, positional=("project",), required=("project",), read_only=True,
         example="project-history Fjord",
         title=("Project history", "Histórico do projeto"),
         summary=("List saved revisions and build reports.", "Lista versões salvas e relatórios de exportação."),
         params={"project":PROJECT})
def project_history(ctx,args):
    from .history import records
    project=ctx.project(args["project"])
    return {"queue":records(project,"queue")[::-1],"versions":records(project,"versions"),"builds":records(project,"builds")}


@feature("read_revision", group=G_PROJECTS, positional=("project","revision"), required=("project","revision"),
         read_only=True,example="read-revision Fjord 1790000000000000000-123456789abc",
         title=("Read revision", "Ler versão"),
         summary=("Load a validated snapshot without replacing the project.",
                  "Lê uma versão validada sem substituir o projeto."),
         params={"project":PROJECT,"revision":s("Revision identifier from project-history.",
                                             "Identificador da versão em project-history.")})
def read_revision(ctx,args):
    from .history import revision
    return {"document":revision(ctx.project(args["project"]),args["revision"])}

