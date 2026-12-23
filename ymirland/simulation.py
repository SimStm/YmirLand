"""Deterministic grid simulations. Closed boundaries, one unit of area per cell."""
import numpy as np

# Pair adjacent cells once, without wrapping opposite sides of the field.
EDGES = ((np.s_[:-1, :], np.s_[1:, :]), (np.s_[:, :-1], np.s_[:, 1:]))


def transport(surface, fluid, tracer=None, mobility=.22):
    """Limit each outgoing flux to a quarter of donor volume, including on steep beds."""
    delta = np.zeros_like(fluid)
    moved = np.zeros_like(fluid)
    if tracer is not None:
        change = np.zeros_like(tracer)
        volume = np.maximum(fluid, 1e-12)
        density = tracer / (volume[..., None] if tracer.ndim == 3 else volume)
    for left, right in EDGES:
        flow = np.clip((surface[left]-surface[right])*mobility, -.25*fluid[right], .25*fluid[left])
        delta[left] -= flow
        delta[right] += flow
        moved[left] += np.maximum(flow, 0)
        moved[right] += np.maximum(-flow, 0)
        if tracer is not None:
            flux = flow[..., None] if tracer.ndim == 3 else flow
            cargo = flux*np.where(flux>0, density[left], density[right])
            change[left] -= cargo
            change[right] += cargo
    if tracer is not None:
        tracer += change
    fluid += delta
    return moved


def hydro(bed, rain, steps, erosion, evaporation, paint=None, state=None, activity=None):
    """Water input and evaporative loss are explicit. Suspended mass moves with water."""
    if state is None:
        ground = bed.copy()
        water, sediment, discharge = (np.zeros_like(bed) for _ in range(3))
        pigment = None if paint is None else np.zeros_like(paint)
    else:
        ground, water, sediment, discharge, pigment = state
    if pigment is None and ground.dtype == np.float32:
        from . import gpu
        done = gpu.attempt(len(bed), lambda c: c.hydro((ground, water, sediment, discharge), rain, steps, erosion, evaporation, activity))
        if done:
            return (*done, None)
    for _ in range(steps):
        water += rain
        if pigment is not None:
            pigment += paint*np.asarray(rain)[..., None]
        tracer = pigment if pigment is not None else sediment
        moved = transport(ground+water, water, tracer)
        discharge += moved
        if pigment is None and erosion:
            capacity = erosion*moved
            exchange = (capacity-sediment)*.32
            if activity is not None:
                activity["wear"] += np.maximum(exchange,0)
                activity["deposits"] += np.maximum(-exchange,0)
            ground -= exchange
            sediment += exchange
        water *= 1-evaporation
    return ground, water, sediment, discharge, pigment


def slide(a, strength, steps, mask):
    """Relax slopes above the angle threshold with conservative pair exchanges."""
    bed = a.copy()
    limit = np.ptp(a)*(4-3.8*strength)/len(a)
    if a.dtype == np.float32:
        from . import gpu
        done = gpu.attempt(len(a), lambda c: c.relax(a, float(limit), .12*strength, steps, mask))
        if done is not None:
            return done
    for _ in range(steps):
        delta = np.zeros_like(a)
        for left, right in EDGES:
            diff = bed[left]-bed[right]
            flux = np.sign(diff)*np.maximum(0, np.abs(diff)-limit)*(.12*strength)
            if mask is not None:
                flux *= np.minimum(mask[left],mask[right])
            delta[left] -= flux
            delta[right] += flux
        bed += delta
    return bed


def habitat(z, moisture, steps, sea, seed, mask):
    dy, dx = np.gradient(z)
    slope = np.hypot(dx,dy)*len(z)
    viable = np.clip(1-slope/3,0,1)*(z>sea)*np.clip((.9-z)*6,0,1)
    if mask is not None:
        viable *= mask
    rng = np.random.default_rng(seed)
    trees = (rng.random(z.shape,dtype=np.float32)<.065)*viable
    grass = (rng.random(z.shape,dtype=np.float32)<.12)*(viable-trees)
    def spread(pop):
        p = np.pad(pop,1,mode="edge")
        return (p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])*.25
    for _ in range(steps):
        space = np.maximum(0,viable-trees-grass)
        tree_gain = (trees+.55*spread(trees))*(.1+moisture)*(1-z)
        grass_gain = (grass+.7*spread(grass))*(1.1-moisture*.8)
        scale = space/np.maximum(1,tree_gain+grass_gain)
        trees += tree_gain*scale
        grass += grass_gain*scale
    return trees, grass


def simulate(node, a, b, mask, seed, directory=None, receipt=None, shared=None):
    from .terrain import unit, transform
    op = node["op"]
    t = node["amount"]/100
    steps = node.get("iterations",12)
    span = max(float(np.ptp(a)),1.)
    z = unit(a)
    if op=="talusYL":
        from .node_settings import settings
        chosen = settings(node)
        if chosen["style"]=="scree":
            from .erosion import scree
            return scree(a,node["amount"],steps,chosen["angle"],mask)
        if chosen["style"]=="repose":
            from .erosion import repose
            return repose(a,node["amount"],steps,chosen["angle"],mask)
        return slide(a,t,steps,mask)
    if op=="snowDepthYL":
        thickness = transform("snowYL",a,None,None,node["amount"])-a
        return np.clip(thickness/(span*.12),0,1)*(1 if mask is None else mask)
    if op=="iceYL":
        ice = np.zeros_like(a)
        ground = a.copy()
        source = np.maximum(z-node.get("snowline",55)/100,0)*span*.045
        if mask is not None:
            source *= mask
        for _ in range(steps):
            ice += source
            motion = transport(ground+ice,ice,mobility=.15)
            ground -= motion*t*.22
            ice *= .91+.08*z
        return slide(ground,t*.65,steps//2,mask)
    if op in ("forestYL","ecologyYL"):
        trees, grass = habitat(z,t,steps,node.get("sea",18)/100,seed,mask)
        if op=="forestYL":
            return trees+grass
        base = transform("colorYL",a,None,None,50)
        return (base*(1-trees-grass)[...,None]+trees[...,None]*np.array([.05,.23,.14],np.float32)
                +grass[...,None]*np.array([.54,.64,.23],np.float32))
    from .checkpoints import solve, DEFAULTS
    paint = b if op=="pigmentYL" else None
    channel = node.get("channel","suspended")
    # Keep one small, evaluation-local solve. Indexed inputs are immutable inside this DAG.
    reuse = (shared is not None and op in ("hydroYL","sedimentYL") and len(a)<=1025
             and receipt is None and not node.get("phases") and not node.get("hold"))
    if reuse:
        key = (node["a"],node.get("mask"),node.get("broad",0),a.shape,*(node.get(k,v) for k,v in DEFAULTS.items()))
        if key not in shared:
            shared.clear()
            maps = {name:np.zeros_like(a) for name in ("wear","deposits")}
            ground,_,sediment,flow,_ = solve(node,a,None,mask,span,None,None,maps)
            shared[key] = dict(maps,ground=ground,suspended=sediment,flow=flow)
        layers = shared[key]
        if op=="hydroYL":
            return layers["ground"]
        return unit(np.log1p(layers["flow"]) if channel=="flow" else layers[channel])
    activity = None
    if op=="sedimentYL" and channel in ("wear","deposits"):
        # A saved fluid state has no history of material picked up and redeposited.
        activity = {key:np.zeros_like(a) for key in ("wear","deposits")}
    ground, water, sediment, discharge, pigment = solve(node,a,paint,mask,span,directory,receipt,activity)
    if node.get("hold"):
        t = node["phases"][-1]["amount"]/100
    if op=="floodYL":
        return a+water
    if op=="depthYL":
        return np.clip(water/(span*.12),0,1)
    if op=="sedimentYL":
        if activity is not None:
            return unit(activity[channel])
        if channel=="flow":
            return unit(np.log1p(discharge))
        return unit(sediment)
    if op=="runoffYL":
        return unit(np.log1p(discharge*t))
    if op=="streamYL":
        channel = np.maximum(unit(discharge)-node.get("threshold",20)/100,0)
        return a-span*t*.2*channel
    if op=="pigmentYL":
        # Wet pigment concentration, with the original colour retained in dry cells.
        wet = pigment/np.maximum(water,1e-8)[...,None]
        return np.where((water>1e-8)[...,None],b*(1-t)+np.clip(wet,0,1)*t,b)
    return ground
