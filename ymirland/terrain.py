"""Deterministic ridged terrain and 16-bit height fields."""
import base64
import hashlib
import json
import os
import time
import threading
from collections import Counter, OrderedDict
from io import BytesIO

import numpy as np
from PIL import Image


def persistence(roughness):
    """Amplitude kept per octave. Below 0.5 slopes get gentler at finer scales, as in natural relief."""
    return 0.30 + roughness * 0.0025


def generate(size=513, seed=42, relief=600, roughness=60, erosion=4):
    rng = np.random.default_rng(seed)
    x = np.linspace(-1, 1, size, dtype=np.float32)
    h = np.zeros((size, size), np.float32)
    weight = 1.0
    for octave in range(9):
        cells = 4 * 2**octave + 1
        if cells * 4 > size:  # finest features span at least four samples: no single-sample spikes
            break
        noise = rng.uniform(-1, 1, (cells, cells)).astype(np.float32)
        layer = np.asarray(Image.fromarray(noise).resize((size, size), Image.Resampling.BICUBIC))
        ridge = np.maximum(0, 1 - np.abs(layer)) ** 2
        h += ridge * weight * persistence(roughness) ** octave
        weight = np.clip(ridge * 1.8, 0.1, 1)
    h *= np.exp(-1.6 * (x*x + x[:, None]**2))
    h *= relief / max(float(h.max()), 1e-6)
    return relax(h, erosion)


def relax(h, erosion):
    size = h.shape[0]
    if erosion and h.dtype == np.float32 and h.shape == (size, size):
        from . import gpu
        done = gpu.attempt(size, lambda c: c.relax(h, 2000/size, .18, erosion))
        if done is not None:
            return done
    # Conservative talus relaxation with closed boundaries.
    for _ in range(erosion):
        delta = np.zeros_like(h)
        for field, change in ((h, delta), (h.T, delta.T)):
            slope = np.diff(field, axis=0)
            flux = np.sign(slope) * np.maximum(abs(slope) - 2000 / size, 0) * 0.18
            change[:-1] += flux
            change[1:] -= flux
        h += delta
    return h


def encode(image):
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def output(h, samples=129):
    low, high = float(h.min()), float(h.max())
    pixels = np.rint((h-low) * (65535 / max(high-low, 1e-6))).clip(0, 65535).astype(np.uint16)
    samples = min(samples, max(h.shape))
    data = {"min_m": low, "max_m": high, "png": encode(Image.fromarray(pixels))}
    if samples > 1025:
        # A dense grid travels as 16-bit numbers between min_m and max_m; the list stays small.
        fine = pixels if h.shape == (samples, samples) else np.asarray(Image.fromarray(pixels.astype(np.float32)).resize((samples, samples))).round().astype(np.uint16)
        data["heights"] = {"side": samples, "data": base64.b64encode(fine.astype("<u2").tobytes()).decode("ascii")}
        samples = 129
    return {**data, "preview": np.asarray(Image.fromarray(h).resize((samples, samples))).round(3).tolist()}


def smaller(image, limit=2049):
    """A picture for the screen. An export keeps every pixel."""
    if len(image) <= limit:
        return image
    bands = image if image.ndim == 3 else image[..., None]
    out = np.stack([np.asarray(Image.fromarray(bands[..., k].astype(np.float32)).resize((limit, limit), Image.Resampling.BILINEAR))
                    for k in range(bands.shape[2])], axis=2)
    return out if image.ndim == 3 else out[..., 0]


def computer_memory():
    """Memory of this computer and how much of it is free, in bytes. 0: not known."""
    try:
        if os.name == "nt":
            import ctypes
            class Status(ctypes.Structure):
                _fields_ = [("size", ctypes.c_uint32), ("load", ctypes.c_uint32), ("values", ctypes.c_uint64*7)]
            status = Status(size=64)
            return tuple(status.values[:2]) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else (0, 0)
        page = os.sysconf("SC_PAGE_SIZE")
        free = os.sysconf("SC_AVPHYS_PAGES")*page if "SC_AVPHYS_PAGES" in os.sysconf_names else 0
        return page*os.sysconf("SC_PHYS_PAGES"), free
    except (AttributeError, OSError, ValueError):
        return 0, 0


def room():
    """Bytes that the results of one graph may hold at a time: a third of the computer's memory."""
    return max(384*1024**2, computer_memory()[0]//3)


def unit(h):
    return (h-h.min()) / max(float(np.ptp(h)), 1e-6)


def world_field(world,op,amount,size,seed,relief,roughness):
    """Sample a global integer lattice without normalizing each cell independently."""
    from .tiles import lattice
    coords=np.arange(size,dtype=np.float64)/(size-1)
    result=np.zeros((size,size),np.float32)
    amplitude=1.
    scale=0.
    for octave in range(9):
        cells=(2 if op=="ridges" else 2+int(6*amount/100))<<octave
        if cells*4>=size:
            break
        q=coords*cells
        local=np.floor(q).astype(np.int64)
        f=(q-local).astype(np.float32)
        f=f*f*f*(f*(6*f-15)+10)
        x=local+world["x"]*cells
        z=local+world["z"]*cells
        def row(j):
            key=seed+amount+octave*7919
            return lattice(x,j,key,False)*(1-f)+lattice(x+1,j,key,False)*f
        layer=row(z)*(1-f[:,None])+row(z+1)*f[:,None]
        result+=amplitude*((1-np.abs(layer))**2 if op=="ridges" else (layer+1)*.5)
        scale+=amplitude
        amplitude*=persistence(roughness)
    return np.clip(result/scale,0,1)*relief


def primitive(op, amount, size, seed, relief, roughness, **unused):
    if unused.get("world") and op in ("ridges","noise"):
        return world_field(unused["world"],op,amount,size,seed,relief,roughness)
    h = generate(size, seed + (amount if op == "ridges" else 0), relief, roughness, 0)
    if op == "ridges":
        return h
    x = np.linspace(-1, 1, size, dtype=np.float32)
    y = x[:, None]
    r = np.hypot(x, y)
    t = amount / 100
    detail = h / relief
    if op == "mountain":
        z = np.maximum(0, 1-r)**(0.35+t*2) * (0.6+detail)
    elif op == "mesa":
        z = np.clip((0.26+t*.6-r+detail*.15)*12,0,1)+detail*.08
    elif op == "crater":
        z = .32+.5*np.exp(-((r-.15-t*.5)*14)**2)-.3*(r<.15+t*.5)+detail*.12
    elif op == "volcano":
        z = np.minimum(np.maximum(0, 1-r), .35 + r/(.1+t)) + .13*detail
    elif op == "dunes":
        z = (.5+.5*np.sin((x+.15*np.sin(y*5)+.15*detail)*(10+60*t)))**2 + .18*detail
    elif op == "canyon":
        z = np.tanh(np.abs(x+.28*np.sin(4*y)+.12*detail)*6/(.2+2*t))**3 + detail*.3
    else:
        rng = np.random.default_rng(seed)
        z = np.zeros_like(h)
        for k in range(6):
            side = (3+int(9*t))*2**k
            base = rng.random((side,side), dtype=np.float32)
            z += np.asarray(Image.fromarray(base).resize((size,size),Image.Resampling.BICUBIC)) * .53**k
        if op == "islands":
            z = np.maximum(0, unit(z) - .25 - .4*t - r*.16)
    return unit(z).astype(np.float32)*relief


def drainage(h):
    """Steepest descent on four neighbours, closed edges and no uphill flow."""
    size = h.shape[0]
    padded = np.pad(h,1,constant_values=np.inf)
    best = h.copy()
    target = np.arange(h.size, dtype=np.int32).reshape(h.shape)
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
        neighbor = padded[1+dy:1+dy+size,1+dx:1+dx+size]
        lower = neighbor < best
        target[lower] = np.flatnonzero(lower)+dy*size+dx
        best[lower] = neighbor[lower]
    area = np.ones(h.size, np.float32)
    target = target.ravel()
    for idx in np.argsort(h,axis=None)[::-1]:
        if target[idx] != idx:
            area[target[idx]] += area[idx]
    return np.log(area.reshape(h.shape))


def raster(node, size, relief, nearest=False):
    from .features import FeatureError
    try:
        with Image.open(BytesIO(base64.b64decode(node.get("image",""),validate=True)),formats=["PNG","JPEG"]) as image:
            if image.width*image.height > 16777216:
                raise FeatureError("Maximum 16 megapixels")
            if node["op"] == "textureFile":
                return np.asarray(image.convert("RGB").resize((size,size),Image.Resampling.NEAREST if nearest else None),np.float32)/255
            is16 = image.mode.startswith("I;16")
            gray = image if is16 else image.convert("L")
            pixels = np.asarray(gray.resize((size,size)),np.float32)/(65535 if is16 else 255)
            if node["op"] == "maskFile":
                return pixels
            low = node.get("low",0)
            return low + pixels*(node.get("high",relief)-low)
    except (ValueError,OSError,Image.DecompressionBombError) as e:
        raise FeatureError("Choose a valid PNG or JPEG") from e


def transform(op, a, b, mask, amount, world_range=None):
    t = amount/100
    z = unit(a) if world_range is None else np.clip(a/world_range,0,1)
    size = len(a)
    if op == "thermal":
        result = relax(a.copy(),amount)
    elif op == "terraces":
        step = max(float(np.ptp(a)),1)/(amount+2)
        result = a.min()+np.rint((a-a.min())/step)*step
    elif op in ("invert","reverseYL"):
        result = 1-a if op=="reverseYL" else a.min()+a.max()-a
    elif op in ("mix","blendYL"):
        if mask is not None and a.ndim==3:
            mask = mask[...,None]
        result = (1-t)*a+t*b
    elif op == "maskMix":
        result = a*(1-t+t*b)
    elif op == "addHeight":
        result = a+t*b
    elif op == "subtract":
        result = a-t*b
    elif op == "maximum":
        result = a*(1-t)+np.maximum(a,b)*t
    elif op == "smoothYL":
        small = max(2, int(size/(1+amount*.4)))
        result = np.asarray(Image.fromarray(a).resize((small,small)).resize(a.shape))
    elif op == "warpYL":
        y,x = np.indices(a.shape,dtype=np.float32)
        result = a[np.clip(y+size*t*.1*np.sin(x*15/size),0,size-1).astype(int),
                   np.clip(x+size*t*.1*np.sin(y*10/size),0,size-1).astype(int)]
    elif op == "rotateYL":
        result = np.asarray(Image.fromarray(a).rotate(360*t, Image.Resampling.BILINEAR, fillcolor=float(a.min())))
    elif op == "mirrorYL":
        result = a[:,::-1]
    elif op == "scaleYL":
        result = a*2*t
    elif op == "snowYL":
        dy,dx=np.gradient(z)
        shelter=np.clip(1+dx*size*.15,0,1)
        retention=1/(1+np.hypot(dx,dy)*size*.2)
        result = a + np.maximum(z-t,0)*np.ptp(a)*.12*retention*shelter
    elif op == "waterYL":
        result = np.maximum(a,a.min()+np.ptp(a)*t)
    elif op == "rainYL":
        result = a - unit(drainage(a))*np.ptp(a)*t*.12
    elif op == "altitudeYL":
        result = np.clip((z-t)*10+.5,0,1)
    elif op == "shoreYL":
        result = np.clip(1-np.abs(z-t)*35,0,1)
    elif op == "flowYL":
        result = np.clip(unit(drainage(a))*(1+t*6),0,1)
    elif op == "mineralYL":
        # Scale gradients to the grid extent so changing sample density preserves slopes.
        dy,dx = np.gradient(unit(a))
        slope = np.hypot(dx,dy)*(len(a)-1)
        rock = np.clip((slope-1.2)/3,0,1)
        base = transform("colorYL",a,None,None,50)
        def tint(rgb,weight):
            w = weight[...,None]
            return base*(1-w)+np.asarray(rgb,np.float32)*w
        base = tint((.43,.39,.35),rock*.92)
        base = tint((.075,.16,.15),np.sqrt(np.clip(b,0,1))*amount/100)
        if mask is not None:
            base = tint((.85,.67,.43),np.sqrt(np.clip(mask,0,1))*amount/100)
        return base
    elif op == "colorYL":
        f = z**(.45+1.1*t)
        colors = np.array([[18,49,53],[43,95,72],[142,152,97],[129,100,83],[185,197,202],[250,252,255]],np.float32)
        result = np.stack([np.interp(f,np.linspace(0,1,6),channel) for channel in colors.T],axis=2).astype(np.float32)/255
    elif op in ("slopeYL","curvatureYL","normalYL"):
        dy,dx = np.gradient(z)
        if op == "slopeYL":
            result = np.clip(np.hypot(dx,dy)*size*.16-t,0,1)
        elif op == "curvatureYL":
            result = np.clip(.5+(np.gradient(dx,axis=1)+np.gradient(dy,axis=0))*size*(.1+t),0,1)
        else:
            v = np.stack([-dx*size*t,dy*size*t,np.ones_like(dx)],axis=2)
            result = .5+.5*v/np.linalg.norm(v,axis=2,keepdims=True)
    else:
        raise ValueError(op)
    return result if mask is None else a+(result-a)*mask


_baked = OrderedDict()
_bake_lock = threading.Lock()


def resample(field,size):
    if len(field)==size:
        return field
    if field.ndim==3:
        return np.stack([resample(field[...,i],size) for i in range(field.shape[2])],axis=2)
    return np.array(Image.fromarray(field.astype(np.float32,copy=False)).resize(
        (size,size),Image.Resampling.BILINEAR))


def lateral_shift(node,field,mask):
    """Signed XZ direction and distance as a fraction of the original world width."""
    angle = np.deg2rad(node.get("bearing",90))
    level = node.get("ledge",55)/100
    band = max(1,node.get("transition",25))/100
    t = np.clip((unit(field)-level)/band+.5,0,1)
    shift = t*t*(3-2*t)*(node["overhang"]/100)
    if mask is not None:
        shift *= np.clip(mask,0,1)
    return [float(np.sin(angle)),float(-np.cos(angle))],shift


def evaluate(graph, *, render=False, samples=129, checkpoint_dir=None, receipt=None, mesh_data=None, shading_width=None, also=None, **settings):
    from .graph import OPTIONAL, validate_graph, PORTS
    from .node_settings import settings as named, TAPS
    from .features import FeatureError
    if not validate_graph(graph):
        raise FeatureError("Invalid graph, incompatible port or cycle")
    from .filters import apply
    from .simulation import simulate
    started = time.perf_counter()
    timings = []
    from .parameters import resolve
    cache = {}
    defaults = {"size":513,"seed":42,"roughness":60,"relief":600,"ground":2000,**settings}
    if "world" in graph:
        defaults["world"]=graph["world"]
    shared_hydro = {}
    # Maps left by a simulation, kept only when a tap node reads them.
    tapped = {}
    nodes = resolve(graph,defaults)
    limit = room()
    # A result leaves memory after the last node that reads it.
    wanted_by = Counter(n[p] for n in nodes for p in ("a","b","mask","c") if p in n)
    wanted_by.update([graph["output"],*(also or ())])
    if nodes[graph["output"]]["op"]=="surfaceYL":
        wanted_by.update(nodes[graph["output"]][p] for p in ("b","mask") if p in nodes[graph["output"]])
    computed = set()
    most = 0

    def held():
        return sum({id(x):x.nbytes for x in (*cache.values(),*(m for t in tapped.values() for m in t.values()))}.values())

    def release(node, ports):
        for port in ports:
            if port not in node:
                continue
            source = node[port]
            wanted_by[source] -= 1
            if wanted_by[source]<=0:
                cache.pop(source,None)
                tapped.pop(source,None)

    def compute(index):
        nonlocal most
        if index in cache:
            return cache[index]
        computed.add(index)
        node = nodes[index]
        op, amount = node["op"], node["amount"]
        kind, ports = PORTS[op]
        if node.get("bypass") and ports and ports[0]==kind and "a" in node:
            cache[index] = compute(node["a"])
            release(node,("a","b","mask","c"))
            return cache[index]
        if op=="switchYL":
            port = "a" if amount<50 else "b"
            if port not in node:
                raise FeatureError("Connect the selected branch")
            cache[index]=compute(node[port])
            release(node,("a","b","mask","c"))
            timings.append({"node": index+1,"op":op,"ms":0})
            return cache[index]
        if op=="cacheYL" and "a" in node:
            refs = {}
            def visit(j):
                if j in refs:
                    return
                refs[j] = nodes[j]
                for port in ("a","b","mask","c"):
                    if port in nodes[j]:
                        visit(nodes[j][port])
            visit(node["a"])
            key = hashlib.sha256(json.dumps([defaults,node["a"],refs],sort_keys=True).encode()).digest()
            with _bake_lock:
                if key in _baked:
                    cache[index]=_baked[key]
                    timings.append({"node":index+1,"op":op,"ms":0,"hit":True})
                    return cache[index]
        inputs = {}
        for port, expected in zip(("a","b","mask","c"),ports):
            if expected=="-":
                continue
            if port in node:
                inputs[port] = compute(node[port])
            elif port != "mask" and port not in OPTIONAL.get(op,()):
                raise FeatureError(f"Connect {index+1}.{port}")
        size = min(node.get("resolution") or defaults["size"],defaults["size"])
        if op in ("cacheYL","surfaceYL"):
            size = defaults["size"]
        inputs = {k:resample(v,size) for k,v in inputs.items()}
        a,b,mask = (inputs.get(k) for k in ("a","b","mask"))
        start = time.perf_counter()
        if op=="cacheYL":
            result = a
            with _bake_lock:
                _baked[key] = a
                while len(_baked)>4:
                    _baked.popitem(last=False)
        elif op in ("glacierYL","floesYL","polarYL"):
            from .polar import polar
            result = polar(node,a,mask,defaults["seed"])
        elif op in ('hydroYL', 'floodYL', 'depthYL', 'sedimentYL', 'pigmentYL', 'talusYL', 'iceYL', 'snowDepthYL', 'forestYL', 'ecologyYL', 'runoffYL', 'streamYL'):
            result = simulate(node,a,b,mask,defaults["seed"],checkpoint_dir,
                              receipt if index==graph["output"] else None,shared_hydro)
        elif op in TAPS:
            from . import erosion
            s, steps = named(node), node.get("iterations",12)
            from .memo import remember
            from .build import ground_width
            # Slopes and stones are measured in metres.
            tall = round(max(float(np.ptp(a)),1.)/ground_width(graph,defaults["ground"]),4)
            if op=="rockfallYL":
                from .rockfall import fall
                result, maps = remember(op,fall,a,amount,steps,s,mask,defaults["seed"],1/max(tall,1e-3))
            elif op in ("windSandYL","meanderYL","plantsYL"):
                from . import meander, plants, sand
                run = {"windSandYL":sand.drift,"meanderYL":meander.flow,"plantsYL":plants.grow}[op]
                result, maps = remember(op,run,a,amount,steps,s,mask,defaults["seed"],tall)
            else:
                result, maps = (remember(op,erosion.erode,a,amount,steps,s,mask,defaults["seed"],tall) if op=="erodeYL"
                                else remember(op,erosion.snow,a,amount,steps,s,mask))
            wanted = {named(n)["map"] for n in nodes if n["op"]=="tapYL" and n.get("a")==index}
            tapped[index] = {k:v for k,v in maps.items() if k in wanted}
        elif op=="tapYL":
            maps = tapped.get(node["a"],{})
            field = maps.get(named(node)["map"])
            # A bypassed simulation did nothing, and a map the source does not make is empty.
            result = np.zeros((size,size),np.float32) if field is None else resample(field,size)**(2**((50-amount)/25))
        elif op in ("rampYL","layerYL","weatherYL","carryYL","rangeYL"):
            from .surface import apply as paint
            result = paint(node,a,b,mask,inputs.get("c"),defaults["seed"])
        elif op in ("landYL","landMaskYL"):
            from .landcover import node as land
            source = nodes[node["a"]]
            if source["op"]=="textureFile" and not source.get("bypass"):
                a = raster(source,size,0,nearest=True)  # a colour between two classes would be a third one
            result = land(named(node),a,mask,amount)
        elif op in ("levelsYL","mergeYL","cellsYL"):
            from .heights import apply as shape
            result = shape(node,a,b,mask,size,defaults["relief"],defaults["seed"])
        elif op in ("gradientYL","bedsYL","slabsYL","jointsYL","iceCutYL"):
            from .rock import apply as rock
            result = rock(node,a,mask,size,defaults["relief"],defaults["seed"])
        elif op in ("pathYL","maskPaint"):
            result = apply(node,a,b,mask,None,size)
        elif op in ("textureFile","heightfile","maskFile"):
            result = raster(node,size,defaults["relief"])
        elif op=="modelYL":
            from .mesh import import_obj
            result = import_obj(node,size)
        elif node.get("set",{}).get("style")=="natural" and not ports and "world" not in defaults:
            from .landform import landform
            from .memo import remember
            result = remember(op,landform,op,amount,size,defaults["seed"],defaults["relief"],defaults["roughness"])
        elif not ports:
            result = primitive(op,amount,**{**defaults,"size":size})
        elif op=="surfaceYL":
            result = a
        else:
            result = apply(node,a,b,mask,inputs.get("c"),size)
        result = resample(result,defaults["size"])
        if not np.isfinite(result).all() or np.abs(result).max()>1e8:
            raise FeatureError("Height or colour exceeded the supported range")
        timings.append({"node":index+1,"op":op,"resolution":size,"amount":amount,"ms":round((time.perf_counter()-start)*1000,3)})
        cache[index] = result
        most = max(most,held())
        if most>limit:
            raise FeatureError("Reduce resolution or graph size")
        release(node,("a","b","mask","c"))
        return result

    index = graph["output"]
    field = compute(index)
    for extra in also or ():  # other nodes wanted by the caller, from the same run
        also[extra] = compute(extra)
    if not render:
        return field
    node = nodes[index]
    kind = PORTS[node["op"]][0]
    image = None
    if kind=="t":
        image = field
        field = np.zeros(field.shape[:2],np.float32)
    elif kind=="m":
        image = field
        field = field*100
    elif node["op"]=="surfaceYL" and not node.get("bypass"):
        image = compute(node["b"])
        weight = node["amount"]/100
        if "mask" in node:
            weight = weight*compute(node["mask"])[...,None]
        if "mask" in node or node["amount"]!=100:
            base = transform("colorYL",field,None,None,50)
            image = base+(image-base)*weight
    if render=="fields":
        return field,image,kind
    if mesh_data is not None and "world" in graph:
        mesh_data["world_field"]=field
    moved = node["op"]=="surfaceYL" and node.get("overhang") and not node.get("bypass")
    if mesh_data is not None:  # an export reads the heights as they are
        mesh_data["field"] = image if kind=="m" else field
        data = {"min_m":float(field.min()),"max_m":float(field.max())}
    else:
        data = output(field, min(samples,1025) if moved or kind!="h" else samples)
    if "world" in graph and node["op"] in ("ridges","noise"):
        data["world_range"]=defaults["relief"]
    if moved:
        direction,shift = lateral_shift(node,field,compute(node["mask"]) if "mask" in node else None)
        if mesh_data is not None:
            mesh_data.update(direction=direction,shift=shift)
        else:
            n = len(data["preview"])
            offsets = Image.fromarray(shift.astype(np.float32)).resize((n,n),Image.Resampling.BILINEAR)
            data["displacement"] = {"direction":direction,"shift":np.asarray(offsets).round(7).tolist()}
    if image is not None:
        if mesh_data is not None:
            mesh_data["image"] = image
        else:
            data["texture"] = encode(Image.fromarray(np.rint(np.clip(smaller(image),0,1)*255).astype(np.uint8)))
    elif kind=="h" and mesh_data is None:
        # Same base colour the export writes (base-color.png and the Unity tiles), so the preview matches the engine.
        albedo = transform("colorYL",field,None,None,50,data.get("world_range"))
        if len(albedo)>1025:
            albedo = np.stack([np.asarray(Image.fromarray(albedo[...,k]).resize((1025,1025),Image.Resampling.BILINEAR))
                               for k in range(3)],axis=2)
        data["albedo"] = encode(Image.fromarray(np.rint(np.clip(albedo,0,1)*255).astype(np.uint8)))
    if shading_width and kind=="h" and "displacement" not in data:
        from .shading import preview
        data.update(preview(field,shading_width))
    data["report"] = {"nodes":len(nodes), "evaluated":len(computed),
                      "edges":sum(k in n for n in nodes for k in ("a","b","mask","c")),
                      "retained_bytes":most,
                      "elapsed_ms":round((time.perf_counter()-started)*1000,2),
                      "profile":sorted(timings,key=lambda r:-r["ms"])}
    data["kind"] = kind
    return data
