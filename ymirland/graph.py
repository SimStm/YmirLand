"""Typed terrain DAG. Missing links are valid while editing."""

STACK_FILTERS = {"thermal", "terraces", "smoothYL", "warpYL", "scaleYL", "rotateYL", "invert", "mirrorYL"}

PORTS = {
    "transferYL": ("h","hhm"),
    "swatchYL": ("t","h"),
    "stackYL": ("h", "h-m"),
    "receiveYL": ("h", "h"),
    "modelYL": ("h", ""),
    "hydroYL": ("h", "h-m"),
    "floodYL": ("h", "h-m"),
    "depthYL": ("m", "h-m"),
    "sedimentYL": ("m", "h-m"),
    "pigmentYL": ("t", "htm"),
    "talusYL": ("h", "h-m"),
    "glacierYL": ("h", "h-m"),
    "floesYL": ("m", "h-m"),
    "polarYL": ("t", "h-m"),
    "iceYL": ("h", "h-m"),
    "snowDepthYL": ("m", "h-m"),
    "forestYL": ("m", "h-m"),
    "ecologyYL": ("t", "h-m"),
    "runoffYL": ("m", "h-m"),
    "streamYL": ("h", "h-m"),

    "pathYL": ("m", ""),
    "roadYL": ("h", "h-m"),
    "brushYL": ("h", "h-m"),
    "rocksYL": ("h", "h-m"),
    "moveYL": ("h", "h-m"),
    "strataYL": ("m", "h"),
    "contourYL": ("t", "h"),
    "wetYL": ("t", "h"),
    "wearYL": ("t", "h"),
    "paletteYL": ("t", "ht"),
    "gradeYL": ("t", "t"),
    "aoYL": ("m", "h"),
    "biomeYL": ("m", "h"),
    "riverYL": ("h", "h-m"),
    "debrisYL": ("m", "h"),
    "sandYL": ("h", "h-m"),
    "portalYL": ("h", "h"),
    "repeatYL": ("h", "h-m"),
    "switchYL": ("h", "hh"),
    "logicYL": ("m", "mm"),
    "combineYL": ("h", "hh-h"),
    "cacheYL": ("h", "h"),
    "slopeRock": ("t", "h"),
    "lutYL": ("t", "h"),
    "maskPaint": ("m", ""),

    "ridges": ("h", ""),
    "mountain": ("h", ""),
    "crater": ("h", ""),
    "mesa": ("h", ""),
    "dunes": ("h", ""),
    "canyon": ("h", ""),
    "volcano": ("h", ""),
    "islands": ("h", ""),
    "noise": ("h", ""),
    "heightfile": ("h", ""),
    "thermal": ("h", "h-m"),
    "terraces": ("h", "h-m"),
    "invert": ("h", "h-m"),
    "mix": ("h", "hhm"),
    "addHeight": ("h", "hhm"),
    "maximum": ("h", "hhm"),
    "subtract": ("h", "hhm"),
    "smoothYL": ("h", "h-m"),
    "warpYL": ("h", "h-m"),
    "rotateYL": ("h", "h-m"),
    "mirrorYL": ("h", "h-m"),
    "scaleYL": ("h", "h-m"),
    "snowYL": ("h", "h-m"),
    "waterYL": ("h", "h-m"),
    "rainYL": ("h", "h-m"),
    "altitudeYL": ("m", "h"),
    "slopeYL": ("m", "h"),
    "curvatureYL": ("m", "h"),
    "flowYL": ("m", "h"),
    "shoreYL": ("m", "h"),
    "maskFile": ("m", ""),
    "reverseYL": ("m", "m"),
    "maskMix": ("m", "mm"),
    "textureFile": ("t", ""),
    "mineralYL": ("t", "hmm"),
    "colorYL": ("t", "h"),
    "normalYL": ("t", "h"),
    "blendYL": ("t", "ttm"),
    "surfaceYL": ("h", "htm"),

    # Nodes with named settings (node_settings.json).
    "rampYL": ("t", "h-m"),
    "layerYL": ("t", "ttmh"),
    "weatherYL": ("t", "thm"),
    "carryYL": ("t", "thm"),
    "rangeYL": ("m", "h-m"),
    "landYL": ("t", "t-m"),
    "landMaskYL": ("m", "t"),
    "erodeYL": ("h", "h-m"),
    "snowfieldYL": ("h", "h-m"),
    "tapYL": ("m", "h"),
    "levelsYL": ("h", "h-m"),
    "mergeYL": ("h", "hhm"),
    "cellsYL": ("h", ""),
    "gradientYL": ("h", ""),
    "bedsYL": ("h", "h-m"),
    "slabsYL": ("h", "h-m"),
    "jointsYL": ("h", "h-m"),
    "iceCutYL": ("h", "h-m"),
    "rockfallYL": ("h", "h-m"),
    "windSandYL": ("h", "h-m"),
    "meanderYL": ("h", "h-m"),
    "plantsYL": ("h", "h-m"),
}

# Ports that may stay empty, besides every mask.
OPTIONAL = {"layerYL": ("c",)}


def validate_graph(graph):
    if not isinstance(graph, dict):
        return False
    if "world" in graph:
        world=graph["world"]
        if not isinstance(world,dict) or any(type(world.get(k)) is not int or abs(world[k])>1000000 for k in ("x","z")):
            return False
        if type(world.get("width")) is not int or not 1<=world["width"]<=1000000:
            return False
    nodes, output = graph.get("nodes"), graph.get("output")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 64 or type(output) is not int or not 0 <= output < len(nodes):
        return False
    if not isinstance(graph.get("variables",""),str) or len(graph.get("variables",""))>2048:
        return False
    from .checkpoints import valid as valid_checkpoint
    from .node_settings import valid as valid_settings
    saved_steps = 0
    for node in nodes:
        if not isinstance(node, dict) or not isinstance(node.get("op"), str) or node["op"] not in PORTS:
            return False
        for name,limit in (("overhang",25),("ledge",100),("transition",100)):
            if name in node and (node["op"]!="surfaceYL" or type(node[name]) is not int
                                 or not (1 if name=="transition" else 0)<=node[name]<=limit):
                return False
        if type(node.get("export",False)) is not bool:
            return False
        if not valid_checkpoint(node) or not valid_settings(node):
            return False
        if "width_m" in node and (node["op"]!="heightfile" or type(node["width_m"]) not in (int,float)
                                  or not 1<=node["width_m"]<=1000000):
            return False
        saved_steps += sum(p["iterations"] for p in node.get("phases",[]))
        if saved_steps>480:
            return False
        if type(node.get("resolution",0)) is not int or node.get("resolution",0) not in (0,65,129,257,513,1025,2049,4097):
            return False
        if not isinstance(node.get("expression",""),str) or len(node.get("expression",""))>160:
            return False
        for param in ("sourceX","sourceY","destX","destY","radius","feather"):
            if param in node and (type(node[param]) is not int or not 0<=node[param]<=100):
                return False
        if "colors" in node:
            colors=node["colors"]
            if not isinstance(colors,list) or not 2<=len(colors)<=12:
                return False
            for color in colors:
                if not isinstance(color,str) or len(color)!=7 or color[0]!="#" or any(
                        ch not in "abcdefABCDEF0123456789" for ch in color[1:]):
                    return False
        group = node.get("group","")
        if not isinstance(group,str) or len(group)>120 or group.count("/")>7:
            return False
        if node["op"]=="stackYL":
            layers = node.get("layers",[])
            loops = node.get("loops",1)
            if type(loops) is not int or not 0<=loops<=12 or not isinstance(layers,list) or len(layers)>12:
                return False
            for layer in layers:
                if not isinstance(layer,dict) or not isinstance(layer.get("op"),str) or layer["op"] not in STACK_FILTERS:
                    return False
                if type(layer.get("amount")) is not int or not 0<=layer["amount"]<=(30 if layer["op"]=="thermal" else 100):
                    return False
                if type(layer.get("disabled",False)) is not bool:
                    return False
        points = node.get("points", [])
        if not isinstance(points,list) or len(points)>2048 or any(
                not isinstance(p,list) or len(p)!=2 or any(type(v) not in (float,int) or not 0<=v<=1 for v in p) for p in points):
            return False
        if not isinstance(node.get("model",""),str) or len(node.get("model",""))>6000000:
            return False
        if node.get("up","Y") not in ("Y","Z"):
            return False
        if type(node.get("metres",1)) not in (float,int) or not .001<=node.get("metres",1)<=1000:
            return False
        if node.get("channel","suspended") not in ("suspended","flow","wear","deposits"):
            return False
        width = node.get("brushWidth",40)
        if type(width) is not int or not 1 <= width <= 100:
            return False
        for field in ("broad","drift","fragment","freeze","bearing","iterations","rain","evaporation","sea","snowline","threshold"):
            if field in node and (type(node[field]) is not int or not
                    (1 <= node[field] <= 48 if field=="iterations" else 0 <= node[field] <= (360 if field=="bearing" else 100))):
                return False
        amount = node.get("amount")
        if type(amount) is not int or not 0 <= amount <= (30 if node["op"] == "thermal" else 100):
            return False
        if not isinstance(node.get("image",""), str) or len(node.get("image","")) > 6000000:
            return False
        for field in ("low","high","x","y"):
            value = node.get(field,0)
            if type(value) not in (float,int) or not -1e7 <= value <= 1e7:
                return False
    state = [0]*len(nodes)

    def valid(i):
        if state[i]:
            return state[i] == 2
        state[i] = 1
        node = nodes[i]
        ports = PORTS[node["op"]][1].ljust(4, "-")
        for name, kind in zip(("a","b","mask","c"), ports):
            if name not in node:
                continue
            j = node[name]
            if node["op"]=="receiveYL" and (type(j) is not int or not 0<=j<len(nodes) or nodes[j]["op"]!="portalYL"):
                return False
            if type(j) is not int or not 0 <= j < len(nodes) or PORTS[nodes[j]["op"]][0] != kind or not valid(j):
                return False
        state[i] = 2
        return True

    return all(valid(i) for i in range(len(nodes)))
