"""Write one documentation page per node, in English and Brazilian Portuguese.

    .venv/Scripts/python scripts/docs_nodes.py [--check]

Writes ``docs/site/nodes/<name>.md`` and ``docs/site/pt-BR/nodes/<name>.md`` for every node of the Library, plus the list
``nodes/index.md``. Names, types, limits and starting values come from the code (``web/src/items.ts``, ``web/src/i18n.ts``,
``ymirland/graph.py``, ``ymirland/node_settings.json``); the explanations come from ``docs/site/nodes.toml``. A node or a
setting without an explanation stops the script, so a new node cannot ship undocumented. Deterministic. ``--check``
fails when a page is out of date (CI). Never edit the pages by hand. Pictures: ``scripts/docs_node_pictures.py``.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT/"docs"/"site"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ymirland.graph import OPTIONAL, PORTS  # noqa: E402

GROUPS = (("shapes", "sourcesYL"), ("modifiers", "filterYL"), ("masks", "masksYL"), ("textures", "texturesYL"), ("simulations", "simGroupYL"))
SETTLED = {"erodeYL", "snowfieldYL", "iceCutYL", "rockfallYL", "windSandYL", "meanderYL", "plantsYL"}
POLAR = ("glacierYL", "floesYL", "polarYL")
WATER = ("hydroYL", "sedimentYL", "depthYL", "floodYL", "streamYL", "runoffYL", "pigmentYL")
SIMULATIONS = {*SETTLED, *POLAR, *WATER, "talusYL", "iceYL", "snowDepthYL", "forestYL", "ecologyYL"}
FILES = ("textureFile", "heightfile", "maskFile")
# Nodes without a main slider (Properties hides it).
PLAIN = {*FILES, "modelYL", "invert", "mirrorYL", "reverseYL", "portalYL", "receiveYL", "cacheYL"}
DEGREES = {"facing", "spread", "sun", "windFrom", "towards", "dip", "tilt", "bearing"}
FILTER_SLIDER = "strengthYL"


def slider(key, label, default, low=0, high=100):
    return key, label, str(default), f"{low}–{high}"+("°" if key in DEGREES else "")


# Settings the panel keeps in the node itself, in the order of the panel (web/src/panels/TerrainPanels.tsx).
STEPS = slider("iterations", "iterationsYL", 12, 1, 48)
OWN = {
    "surfaceYL": [slider("overhang", "overhangYL", 0, 0, 25), slider("bearing", "headingYL", 90, 0, 360),
                  slider("ledge", "ledgeYL", 55), slider("transition", "transitionYL", 25, 1)],
    "stackYL": [slider("loops", "loopsYL", 1, 0, 12), ("layers", "addLayerYL", "2", "0–12")],
    "transferYL": [slider("sourceX", "sourceXYL", 50), slider("sourceY", "sourceYYL", 50), slider("destX", "destXYL", 68),
                   slider("destY", "destYYL", 50), slider("radius", "radiusYL", 24, 1), slider("feather", "featherYL", 45)],
    "swatchYL": [("colors", "addColorYL", "4", "2–12")],
    "modelYL": [("model", "objFileYL", "–", "OBJ"), ("up", "verticalAxisYL", "Y", "Y, Z"), ("metres", "unitsYL", "m", "m, cm, mm, ft")],
    "textureFile": [("image", "importYL", "–", "PNG, JPEG")], "maskFile": [("image", "importYL", "–", "PNG, JPEG")],
    "heightfile": [("image", "importYL", "–", "PNG, JPEG, TIFF…")],
    "brushYL": [slider("brushWidth", "brushWidth", 40, 1), ("points", "drawYL", "–", "–")],
    **{op: [("points", "drawYL", "–", "–")] for op in ("pathYL", "maskPaint", "roadYL")},
    **{op: [STEPS, slider("sea", "coastYL", 30), slider("snowline", "snowLineYL", 45), slider("freeze", "freezeYL", 38),
            slider("fragment", "fragmentYL", 45), slider("drift", "driftYL", 50), slider("bearing", "bearingYL", 0, 0, 360)]
       for op in POLAR},
    **{op: [STEPS, *([slider("broad", "broadYL", 0)] if op in ("hydroYL", "sedimentYL") else []), slider("rain", "sourceYL", 50),
            slider("evaporation", "evapYL", 4), *([slider("threshold", "thresholdYL", 20)] if op == "streamYL" else []),
            ("phases", "freezePassYL", "–", "–")] for op in WATER},
    **{op: [STEPS, slider("sea", "coastYL", 18)] for op in ("forestYL", "ecologyYL")},
    "iceYL": [STEPS, slider("snowline", "snowLineYL", 55)], "talusYL": [STEPS],
    **{op: [STEPS] for op in SETTLED},
}
OWN["sedimentYL"].insert(0, ("channel", "sedimentYL", "suspended", ("suspended", "flow", "wear", "deposits")))

L = {
    "en": {
        "index": "All nodes", "intro": "Every node of the Library, by group. Each one has a page with a picture, what to connect and what each setting does.",
        "generated": "This page is written by `scripts/docs_nodes.py` from the app. Do not edit it by hand.",
        "add": "Put the pointer over the graph, press `Tab`, type `{name}` and press **Enter**.",
        "add_index": "Put the pointer over the graph and press `Tab`.", "type_index": "Type the name of a node from the tables below and press **Enter**.",
        "read_index": "Click its name here to see what each setting does.",
        "connect": "Connect {what}.", "to": "{what} to **{port}**", "and": " and ",
        "see": "**What you see:** {what}", "use": "How to use", "settings": "Settings", "maps": "Maps of this simulation", "related": "Related",
        "input": "Input", "what": "What to connect", "setting": "Setting", "default": "Default", "range": "Range", "does": "What it does",
        "kinds": {"h": "height", "m": "mask", "t": "colour"},
        "out": {"h": "It gives a **height**. Connect it to another height node, or to **A** of **Surface**.",
                "m": "It gives a **mask**. Connect it to the **Mask** input of any node.",
                "t": "It gives a **colour**. Connect it to **B** of **Surface**, or to a **Texture layer**."},
        "source": "It has no terrain input, so it can be the first node of the graph.",
        "a": {"h": "the terrain to change", "m": "the mask to change", "t": "the colour to change"}, "read": "the terrain to read",
        "mask": "optional: where it acts. White is the full effect and black is none", "maskname": "Mask",
        "before": "{name}: before on the left, after on the right", "alone": "{name}", "both": "Before on the left and after on the right.",
        "nosettings": "This node has nothing to set.", "new": "{value} (new node: {start})", "yes": "on", "no": "off", "onoff": "on, off",
        "common": "{names} the same in every node: see [How nodes work](../terrain/nodes.md#variables).",
        "vars": "**Variables and resolution** is", "bypass": "**Variables and resolution** and **Bypass effect** are",
        "taps": "Click a map in Properties to add it as a mask. It uses the same run, so nothing is computed twice.",
        "node": "Node", "for": "What it is for", "howto": "How nodes work", "ramps": "40 ramps",
    },
    "pt": {
        "index": "Todos os nodes", "intro": "Todos os nodes da Biblioteca, por grupo. Cada um tem uma página com imagem, o que ligar e o que cada ajuste faz.",
        "generated": "Esta página é escrita por `scripts/docs_nodes.py` a partir do app. Não edite à mão.",
        "add": "Ponha o ponteiro sobre o grafo, aperte `Tab`, digite `{name}` e aperte **Enter**.",
        "add_index": "Ponha o ponteiro sobre o grafo e aperte `Tab`.", "type_index": "Digite o nome de um node das tabelas abaixo e aperte **Enter**.",
        "read_index": "Clique no nome dele aqui para ver o que cada ajuste faz.",
        "connect": "Ligue {what}.", "to": "{what} em **{port}**", "and": " e ",
        "see": "**O que você vê:** {what}", "use": "Como usar", "settings": "Ajustes", "maps": "Mapas desta simulação", "related": "Relacionados",
        "input": "Entrada", "what": "O que ligar", "setting": "Ajuste", "default": "Padrão", "range": "Faixa", "does": "O que faz",
        "kinds": {"h": "altura", "m": "máscara", "t": "cor"},
        "out": {"h": "Ele dá uma **altura**. Ligue em outro node de altura, ou em **A** de **Superfície**.",
                "m": "Ele dá uma **máscara**. Ligue na entrada **Máscara** de qualquer node.",
                "t": "Ele dá uma **cor**. Ligue em **B** de **Superfície**, ou em uma **Camada de textura**."},
        "source": "Ele não tem entrada de terreno, então pode ser o primeiro node do grafo.",
        "a": {"h": "o terreno que vai mudar", "m": "a máscara que vai mudar", "t": "a cor que vai mudar"}, "read": "o terreno que vai ser lido",
        "mask": "opcional: onde ele age. Branco é o efeito completo e preto é nenhum", "maskname": "Máscara",
        "before": "{name}: antes à esquerda, depois à direita", "alone": "{name}", "both": "Antes à esquerda e depois à direita.",
        "nosettings": "Este node não tem nada para ajustar.", "new": "{value} (node novo: {start})", "yes": "ligado", "no": "desligado",
        "onoff": "ligado, desligado",
        "common": "{names} em todos os nodes: veja [Como os nodes funcionam](../terrain/nodes.md#variables).",
        "vars": "**Variáveis e resolução** funciona igual", "bypass": "**Variáveis e resolução** e **Ignorar efeito** funcionam igual",
        "taps": "Clique em um mapa em Propriedades para adicioná-lo como máscara. Ele usa a mesma simulação, então nada é calculado duas vezes.",
        "node": "Node", "for": "Para que serve", "howto": "Como os nodes funcionam", "ramps": "40 paletas",
    },
}


def catalog():
    """``{op: {out, ports, amount}}`` in the order of the Library (web/src/items.ts)."""
    text = (ROOT/"web/src/items.ts").read_text("utf-8")
    text = re.sub(r"\s+", " ", text[text.index("export const catalog"):text.index("} as const;", text.index("export const catalog"))])
    return {op: {"out": out, "ports": ports, "amount": int(n)} for op, out, ports, n in re.findall(
        r'"?(\w+)"?: \{ ?"?out"?: ?"(\w)", ?"?ports"?: ?"([^"]*)", ?"?amount"?: ?(\d+) ?\}', text)}


def interface():
    """Reads the page's own words and values: labels, the values a new node starts with, and the labels of the main slider."""
    words = {k: {"pt": pt.replace('\\"', '"'), "en": en.replace('\\"', '"')} for k, pt, en in re.findall(
        r'(\w+): ?\{\s*pt: ?"((?:[^"\\]|\\.)*)",\s*en: ?"((?:[^"\\]|\\.)*)"', (ROOT/"web/src/i18n.ts").read_text("utf-8"))}
    items = (ROOT/"web/src/items.ts").read_text("utf-8")
    block = items[items.index("export const starting"):]
    start = {op: dict((k, v.strip('"')) for k, v in re.findall(r'(\w+):("?[\w-]+"?)', body))
             for op, body in re.findall(r"(\w+):\{([^{}]*)\}", block[:block.index("};")+2])}
    panel = (ROOT/"web/src/panels/TerrainPanels.tsx").read_text("utf-8")
    main = dict(re.findall(r'(\w+):"(\w+)"', re.search(r"const amounts:.*?=\{(.*?)\};", panel, re.S)[1]))
    main |= {"thermal": "erosion", "ridges": "seedOffset", "terraces": "stepsYL", "mix": "weightB", "forestYL": "moistureYL", "ecologyYL": "moistureYL"}
    return words, start, main


def group_of(op, spec):
    if op in SIMULATIONS:
        return "simulations"
    if spec["out"] == "m":
        return "masks"
    if spec["out"] == "t" or op == "surfaceYL":
        return "textures"
    return "modifiers" if spec["ports"] else "shapes"


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


class Pages:
    def __init__(self):
        self.catalog = catalog()
        self.words, self.start, self.main = interface()
        self.texts = tomllib.loads((SITE/"nodes.toml").read_text("utf-8"))
        self.told = self.texts.pop("settings")
        rules = json.loads((ROOT/"ymirland/node_settings.json").read_text("utf-8"))
        self.rules, self.taps = rules["settings"], rules["taps"]
        self.used = set()
        self.problems = []
        for name, group in (("ymirland/graph.py", set(PORTS)), ("docs/site/nodes.toml", set(self.texts))):
            if group != set(self.catalog):
                self.problems.append(f"{name} and the Library differ: {sorted(group ^ set(self.catalog))}")
        self.slugs = {op: slug(self.words[op]["en"]) for op in self.catalog}
        if len(set(self.slugs.values())) != len(self.slugs) or "index" in self.slugs.values():
            self.problems.append("two nodes have the same page name")

    def say(self, op, key, lang):
        name = f"{op}.{key}" if f"{op}.{key}" in self.told else key
        if name not in self.told:
            self.problems.append(f"docs/site/nodes.toml: [settings] has no text for {op}.{key}")
            return ""
        self.used.add(name)
        return self.told[name][lang == "pt"]

    def label(self, key, lang):
        return re.sub(r" · .*", "", self.words[key][lang])

    def rows(self, op, lang):
        """``(label, default, range, text)`` of every setting, in the order of the panel."""
        t, text, words = L[lang], self.texts[op], self.words
        out = []
        if op not in PLAIN:
            if "amount" not in text:
                self.problems.append(f"docs/site/nodes.toml: {op} has no amount")
                return out
            spec = self.catalog[op]
            key = self.main.get(op) or ("thresholdYL" if spec["out"] == "m" and op not in SIMULATIONS-{"snowDepthYL"} else FILTER_SLIDER)
            out.append((self.label(key, lang), str(spec["amount"]), "0–30" if op == "thermal" else "0–100", text["amount"][lang == "pt"]))
        elif "amount" in text:
            self.problems.append(f"docs/site/nodes.toml: {op} has no main slider, so it needs no amount")
        for key, label, default, span in OWN.get(op, ()):
            if isinstance(span, tuple):
                default, span = self.label(default, lang), ", ".join(self.label(k, lang) for k in span)
            out.append((self.label(label, lang), default, span, self.say(op, key, lang)))
        for key, rule in self.rules.get(op, {}).items():
            default, begin = rule["default"], self.start.get(op, {}).get(key)
            if key == "ramp":
                default, span = "–", t["ramps"]
            elif "choices" in rule:
                default, begin = self.label(f"pick_{default}", lang), begin and self.label(f"pick_{begin}", lang)
                span = ", ".join(self.label(f"pick_{c}", lang) for c in rule["choices"])
            elif (rule["min"], rule["max"]) == (0, 1):
                default, span = t["yes" if default else "no"], t["onoff"]
            else:
                span = f"{rule['min']}–{rule['max']}"+("°" if key in DEGREES else "")
            if begin is not None and str(begin) != str(default):
                default = t["new"].format(value=default, start=begin)
            out.append((words[f"set_{key}"][lang], str(default), span, self.say(op, key, lang)))
        return out

    def inputs(self, op, lang):
        """``(port, kind, optional, text)`` of every input."""
        t, text, spec = L[lang], self.texts[op], self.catalog[op]
        for i, kind in enumerate(spec["ports"]):
            if kind == "-":
                continue
            port = ("a", "b", "mask", "c")[i]
            if port in text:
                what = text[port][lang == "pt"]
            elif port == "a":
                what = t["a"][kind] if kind == spec["out"] else t["read"]
            elif port == "mask":
                what = t["mask"]
            else:
                self.problems.append(f"docs/site/nodes.toml: {op} does not say what to connect to {port}")
                continue
            # The third input of Triple mix is a height, and the panel shows it with the letter C.
            yield (t["maskname"] if port == "mask" else port.upper()), t["kinds"][kind], port == "mask" or port in OPTIONAL.get(op, ()), what

    def title_of(self, target, lang):
        file = SITE/("pt-BR" if lang == "pt" else ".")/f"{target.split('#')[0]}.md"
        return re.search(r"^# (.+)$", file.read_text("utf-8"), re.M)[1]

    def link(self, target):
        page, _, anchor = target.partition("#")
        return f"../{page}.md"+(f"#{anchor}" if anchor else "")

    def page(self, op, lang):
        t, text, name = L[lang], self.texts[op], self.words[op][lang]
        about, change, see = text[lang]
        inputs = list(self.inputs(op, lang))
        needed = [t["to"].format(what=what, port=port) for port, _, optional, what in inputs if not optional]
        steps = [t["add"].format(name=name)]
        if needed:
            steps.append(t["connect"].format(what=needed[0] if len(needed) == 1 else ", ".join(needed[:-1])+t["and"]+needed[-1]))
        steps += [change, t["see"].format(what=see[0].lower()+see[1:])]
        lines = [f"# {name}", "", about, "", "## TL;DR", "", *(f"{i}. {s}" for i, s in enumerate(steps, 1)), "", f"## {t['use']}", ""]
        picture = SITE/"public"/"images"/"nodes"/f"{op}.webp"
        if not picture.is_file():
            self.problems.append(f"no picture of {op}: run scripts/docs_node_pictures.py --only {op}")
        pair = bool(self.catalog[op]["ports"])
        lines += [f"![{t['before' if pair else 'alone'].format(name=name)}](/images/nodes/{op}.webp)", ""]
        if pair:
            lines += [t["both"]+" "+t["out"][self.catalog[op]["out"]], "", f"| {t['input']} | {t['what']} |", "| --- | --- |",
                      *(f"| **{port}**{'' if port == t['maskname'] else f' ({kind})'} | {what[0].upper()+what[1:]}. |" for port, kind, _, what in inputs), ""]
        else:
            lines += [t["source"]+" "+t["out"][self.catalog[op]["out"]], ""]
        rows = self.rows(op, lang)
        lines += [f"## {t['settings']}", ""]
        if rows:
            lines += [f"| {t['setting']} | {t['default']} | {t['range']} | {t['does']} |", "| --- | --- | --- | --- |",
                      *(f"| **{label}** | {default} | {span} | {told} |" for label, default, span, told in rows), ""]
        else:
            lines += [t["nosettings"], ""]
        ports = self.catalog[op]["ports"]
        lines += [t["common"].format(names=t["bypass" if ports[:1] == self.catalog[op]["out"] else "vars"]), ""]
        if op in self.taps:
            lines += [f"## {t['maps']}", "", t["taps"], "", *(f"- **{self.words[f'pick_{m}'][lang]}**" for m in self.taps[op]), ""]
        lines += [f"## {t['related']}", "", *(f"- [{self.title_of(s, lang)}]({self.link(s)})" for s in {s.split("#")[0]: s for s in reversed(text["see"])}.values()),
                  f"- [{t['index']}](index.md)", ""]
        return "\n".join(lines)

    def index(self, lang):
        t = L[lang]
        lines = [f"# {t['index']}", "", t["intro"], "", "## TL;DR", "", f"1. {t['add_index']}", f"2. {t['type_index']}", f"3. {t['read_index']}", ""]
        for group, key in GROUPS:
            lines += [f"## {self.words[key][lang]} {{#{group}}}", "", f"| {t['node']} | {t['for']} |", "| --- | --- |",
                      *(f"| [{self.words[op][lang]}]({self.slugs[op]}.md) | {self.texts[op][lang][0]} |" for op in self.of(group)), ""]
        lines += [f"## {t['related']}", "", f"- [{t['howto']}](../terrain/nodes.md)", f"- [{self.title_of('terrain/erosion', lang)}](../terrain/erosion.md)",
                  f"- [{self.title_of('terrain/colour', lang)}](../terrain/colour.md)", ""]
        return "\n".join(lines)

    def of(self, group):
        found = [op for op, spec in self.catalog.items() if group_of(op, spec) == group]
        return sorted(found, key=lambda op: self.words[op]["en"].lower())

    def all(self):
        out = {}
        for lang, base in (("en", SITE), ("pt", SITE/"pt-BR")):
            out[base/"nodes"/"index.md"] = self.index(lang)
            for op in self.catalog:
                out[base/"nodes"/f"{self.slugs[op]}.md"] = self.page(op, lang)
        listing = [{"label": self.words[key]["en"], "pt": self.words[key]["pt"], "pages": [f"nodes/{self.slugs[op]}" for op in self.of(group)]}
                   for group, key in GROUPS]
        out[SITE/"scripts"/"nodes.json"] = json.dumps(listing, ensure_ascii=False, indent=1)+"\n"
        spare = set(self.told)-self.used
        if spare:
            self.problems.append(f"docs/site/nodes.toml: [settings] nothing uses {sorted(spare)}")
        return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="fail when a page is out of date")
    options = ap.parse_args(argv)
    made = Pages()
    pages = made.all()
    if made.problems:
        print("\n".join(dict.fromkeys(made.problems)), file=sys.stderr)
        return 1
    stale = [path for path, text in pages.items() if not path.is_file() or path.read_text("utf-8") != text]
    left = [path for base in (SITE, SITE/"pt-BR") for path in (base/"nodes").glob("*.md") if path not in pages]
    if options.check:
        if stale or left:
            print("out of date (run scripts/docs_nodes.py): "+", ".join(p.relative_to(ROOT).as_posix() for p in (*stale, *left)), file=sys.stderr)
        return int(bool(stale or left))
    for path in stale:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(pages[path], encoding="utf-8", newline="\n")
    for path in left:  # pages of nodes that no longer exist
        path.unlink()
    print(f"{len(made.catalog)} nodes, {len(stale)} files written, {len(left)} removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
