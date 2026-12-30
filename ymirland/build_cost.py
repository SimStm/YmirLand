"""Approximate the high-water mark of a cold export worker, in bytes."""
from collections import Counter

from .features import FeatureError
from .graph import PORTS, validate_graph
from .node_settings import TAPS
from .parameters import resolve

MIB = 1024**2
# Scratch bytes per local sample, including interpolation and intermediate arrays.
SCRATCH = {"mineralYL":108,"pigmentYL":140,"hydroYL":94,"sedimentYL":112,"floodYL":92,"depthYL":92,
           "runoffYL":92,"streamYL":92,"ecologyYL":80,"mountain":48,"ridges":60,"volcano":56,"canyon":68,"islands":48,
           "glacierYL":88,"polarYL":100,"floesYL":88,"modelYL":48,
           "erodeYL":120,"snowfieldYL":84,"tapYL":16,"rampYL":96,"layerYL":96,"weatherYL":128,"carryYL":164,"rangeYL":48,"landYL":64,"landMaskYL":48,"bedsYL":72,"slabsYL":120,"jointsYL":112,"iceCutYL":96,"rockfallYL":150,
           "windSandYL":160,"meanderYL":150,"plantsYL":150}

def unity_seconds(tiles,resolution,roads=0):
    """Time Unity took to import such a grid and its roads on a desktop with 12 cores: 15 s for 64 tiles of 513, 49 s for 16
    of 4097, 22 s for 12,000 roads. A slower computer takes more; the package learns the speed of the one it runs on."""
    return round(tiles*(.19+resolution**2*.16e-6)+roads*.0018)


def unity_memory(roads):
    """Memory, in GB, that the Unity editor needs to build these roads with Arcade Road Builder: in one piece, and in parts of
    at most 4,000 roads that are saved and unloaded one by one. Measured with 48,000 roads and street objects: 33.5 GB and
    13.6 GB. ``exceeds``: this computer has less, or has less free now (Unity may run on another one)."""
    from .terrain import computer_memory
    whole = 3+roads*.00065
    total, free = (round(v/1024**3, 1) for v in computer_memory())
    size = max(500, min(4000, int((total*.35-2.5)/.0022))) if total else 4000
    return {"roads":roads, "whole_gb":round(whole,1), "part_gb":round(2.5+min(size,roads)*.0022,1), "computer_gb":total, "free_gb":free,
            "exceeds":"computer" if total and whole>total else "free" if free and whole>free else None}


CARD = {"erodeYL","snowfieldYL","talusYL","thermal","hydroYL","sedimentYL","floodYL","depthYL","runoffYL","streamYL","iceYL"}


def inputs(doc,profile):
    settings = {k:v for k,v in doc.get("terrain",{}).items()
                if k in ("size","seed","relief","roughness","erosion")}
    graph = doc.get("graph") or {"nodes":[{"op":"ridges","amount":0},
            {"op":"thermal","a":0,"amount":settings.get("erosion",4)}],"output":1}
    if profile=="draft":
        settings["size"]=257
    return graph,settings


def estimate(doc,options):
    graph,settings = inputs(doc,options.get("profile"))
    if not validate_graph(graph):
        raise FeatureError("Invalid terrain graph")
    size = settings.get("size",513)
    pixels = size**2
    nodes = resolve(graph,{"seed":42,"relief":600,"roughness":60,**settings})
    seen = set()
    held = retained = peak = 0
    ports_of = ("a","b","mask","c")
    # As in terrain.evaluate: a result leaves memory after the last node that reads it.
    final = nodes[graph["output"]]
    left = Counter(n[p] for n in nodes for p in ports_of if p in n)
    left.update([graph["output"],*(i for i,n in enumerate(nodes) if n.get("export"))])
    if final["op"]=="surfaceYL":
        left.update(final[p] for p in ("b","mask") if p in final)
    weighs = {}

    def release(node):
        nonlocal held
        for port in ports_of:
            if port in node:
                left[node[port]] -= 1
                if left[node[port]]<=0:
                    held -= weighs.pop(node[port],0)

    def visit(index):
        nonlocal held,retained,peak
        if index in seen:
            return
        seen.add(index)
        node = nodes[index]
        op = node["op"]
        kind,ports = PORTS[op]
        alias = node.get("bypass") and ports and ports[0]==kind and "a" in node
        if alias or op=="switchYL":
            source = "a" if alias or node["amount"]<50 else "b"
            if source in node:
                visit(node[source])
                weighs[index] = weighs.get(node[source],0) if left[node[source]]<=1 else 0
                held += weighs[index]
            release(node)
            return
        for key,port in zip(("a","b","mask","c"),ports):
            if port!="-" and key in node:
                visit(node[key])
        local = min(node.get("resolution") or size,size)
        weigh = 0
        if op not in ("cacheYL","surfaceYL","portalYL","receiveYL"):
            weigh = pixels*(12 if kind=="t" else 4)
        if op in TAPS:  # the maps its taps read, at the terrain's own resolution
            weigh += pixels*4*len({n.get("set",{}).get("map","flow") for n in nodes if n["op"]=="tapYL" and n.get("a")==index})
        weighs[index] = weigh
        held += weigh
        retained = max(retained,held)
        peak = max(peak,held+local**2*SCRATCH.get(op,58 if kind=="t" else 20))
        release(node)

    visit(graph["output"])
    for index,node in enumerate(nodes):
        if node.get("export"):
            visit(index)
    kind = PORTS[nodes[graph["output"]]["op"]][0]
    side = round((size-1)*(options.get("extent") or [0,0,1])[2])+1 if kind=="h" else size
    peak = max(peak,retained+pixels*(24 if kind=="t" else 14))
    package = tile_resolution = 0
    if kind=="h":
        target = options.get("target","generic")
        extra = {"generic":0,"unreal":20,"houdini":14,"both":28}[target]
        vertices = min(side,200 if options.get("tolerance") else 129)**2
        # ZIP output streams to disk. Raster and mesh workspaces are used sequentially.
        package = pixels*10 + max(side**2*(70+extra),side**2*(19+extra)+vertices*1240)
        extra = options.get("formats") or ()
        if extra:  # floats are packed in memory before they reach the ZIP; the GLB holds its pictures
            package += side**2*4*len({"exr","tiff"}&set(extra))+("glb" in extra)*(side**2*16+min(side,4097)**2*12+64*MIB)
        count = options.get("tiles",0)
        if count:
            from .tiles import resolution
            tile_resolution = resolution(side-1,count,options.get("tile_resolution",0))
            strip = min(128,tile_resolution)*tile_resolution
            package = max(package,pixels*10+side**2*38+tile_resolution**2*14+strip*104)
    # Disk, from packages and imports that were measured: what a ZIP holds per sample, and what the same grid takes in a
    # Unity project (its assets, and the copy Unity keeps in Library).
    disk = side**2*13 + 2*MIB if kind=="h" else pixels*4
    disk += side**2*4*len({"exr","tiff"}&set(options.get("formats") or ()))
    unity = seconds = 0
    if tile_resolution:
        from .tiles import colour_side, unity_package_bytes
        samples = (options["tiles"]*tile_resolution)**2
        colours = (options["tiles"]*colour_side(tile_resolution))**2
        disk += samples*2 + colours*2 + unity_package_bytes() + 2*MIB
        unity = samples*4 + int(colours*2.7)
        seconds = unity_seconds(options["tiles"]**2,tile_resolution)
    surface = nodes[graph["output"]]
    if surface.get("overhang") and not surface.get("bypass"):
        peak += pixels*16
        package += pixels*4 + side**2*12
    payload = sum(len(n.get("image",""))+len(n.get("model","")) for n in nodes)
    from . import gpu
    # The graphics library and its buffers, when a simulation starts it.
    card = 260*MIB if size>=gpu.SMALLEST and not gpu.off() and any(nodes[i]["op"] in CARD for i in seen) else 0
    base = 39*MIB + payload*4 + card
    return {"version":1,"tile_resolution":tile_resolution,"size":size,"side":side,"active_nodes":len(seen),"retained_bytes":retained,
            "zip_bytes":disk,"unity_bytes":unity,"unity_seconds":seconds,
            "graph_bytes":peak,"package_bytes":package,"base_bytes":base,
            "estimated_peak_bytes":base+max(peak,package)}
