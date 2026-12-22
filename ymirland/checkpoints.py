"""Portable hydraulic passes with a disposable, content-addressed solver cache."""
import hashlib
import json
from tempfile import NamedTemporaryFile

import numpy as np

from .features import FeatureError

OPS = {"hydroYL","floodYL","depthYL","sedimentYL","pigmentYL","runoffYL","streamYL"}
DEFAULTS = {"amount":50,"iterations":12,"rain":50,"evaporation":4}


def valid(node):
    if "phases" not in node and "hold" not in node:
        return True
    phases = node.get("phases", [])
    if (node["op"] not in OPS or not isinstance(phases,list) or len(phases)>12
            or type(node.get("hold",False)) is not bool or (node.get("hold") and not phases)):
        return False
    for phase in phases:
        if not isinstance(phase,dict) or phase.keys()!=DEFAULTS.keys():
            return False
        for key,value in phase.items():
            if type(value) is not int or not (1<=value<=48 if key=="iterations" else 0<=value<=100):
                return False
    return sum(p["iterations"] for p in phases)<=240


def signature(op, *inputs):
    digest = hashlib.sha256(("hydraulic-v1/"+op).encode())
    for field in inputs:
        if field is None:
            digest.update(b"-")
        else:
            digest.update(str((field.shape,field.dtype.str)).encode())
            digest.update(np.ascontiguousarray(field).view(np.uint8))
    return digest


def location(directory, digest, phases):
    key = digest.copy()
    key.update(json.dumps(phases,sort_keys=True).encode())
    return directory/(key.hexdigest()+".fluid")


def restore(path, bed, paint):
    layout = [bed]*4 + ([] if paint is None else [paint])
    try:
        if path.stat().st_size != 32+sum(x.nbytes for x in layout):
            return None
        with path.open("rb") as f:
            digest = hashlib.sha256()
            state = []
            for template in layout:
                field = np.fromfile(f,dtype=template.dtype,count=template.size).reshape(template.shape)
                digest.update(field.view(np.uint8))
                state.append(field)
            if digest.digest()!=f.read(32):
                return None
            if paint is None:
                state.append(None)
            return tuple(state)
    except (OSError, ValueError):
        return None


def store(path,state):
    path.parent.mkdir(parents=True,exist_ok=True)
    with NamedTemporaryFile(dir=path.parent,delete=False) as f:
        from pathlib import Path
        temp = Path(f.name)
    try:
        digest = hashlib.sha256()
        with temp.open("wb") as f:
            for field in state:
                if field is not None:
                    data = np.ascontiguousarray(field).view(np.uint8)
                    digest.update(data)
                    f.write(data)
            f.write(digest.digest())
            size = f.tell()
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
    # Keep the newest half GiB. Concurrent readers may still have an older file open.
    try:
        total = size
        for old in sorted(path.parent.glob("[0-9a-f]"*64+".fluid"), key=lambda p:p.stat().st_mtime, reverse=True):
            if old!=path:
                total += old.stat().st_size
                if total>512*1024**2:
                    old.unlink(missing_ok=True)
    except OSError:
        pass
    return size


def solve(node,bed,paint,mask,span,directory,receipt,activity=None):
    from .simulation import hydro
    op = node["op"]
    phases = node.get("phases",[])
    active = {k:node.get(k,v) for k,v in DEFAULTS.items()}
    frozen = phases if node.get("hold") else phases+[active]
    # One broad pass precedes the fine simulation. Only its height delta is
    # upsampled, preserving the original terrain's high-frequency relief.
    broad = node.get("broad",0)/100 if op in ("hydroYL","sedimentYL") else 0
    if broad:
        from .terrain import resample
        first = frozen[0]
        size = (len(bed)-1)//4+1
        low = resample(bed,size)
        rain = span*.00012*first["rain"]
        if mask is not None:
            rain *= resample(mask,size)
        maps = None if activity is None else {k:np.zeros_like(low) for k in activity}
        coarse,_,_,flow,_ = hydro(low,rain,first["iterations"],first["amount"]/100,
                                  first["evaporation"]/100,activity=maps)
        bed = bed + broad*resample(coarse-low,len(bed))
        if maps is not None:
            for k in activity:
                activity[k] += broad*resample(maps[k],len(bed))
    state = None
    if directory is not None and (phases or receipt is not None):
        key = signature(op,bed,paint,mask)
        if phases and activity is None:
            state = restore(location(directory,key,phases),bed,paint)
    hit = state is not None
    for phase in frozen[len(phases) if hit else 0:]:
        rain = span*.00012*phase["rain"]
        if mask is not None:
            rain = rain*mask
        strength = phase["amount"]/100
        if op in ("floodYL","depthYL"):
            rain *= strength
        erosion = strength if op in ("hydroYL","sedimentYL") else 0
        state = hydro(bed,rain,phase["iterations"],erosion,phase["evaporation"]/100,paint,state,activity)
    if receipt is not None:
        try:
            size = store(location(directory,key,frozen),state)
        except OSError as exc:
            raise FeatureError("Cannot write erosion checkpoint") from exc
        receipt.update(phases=frozen,steps=sum(p["iterations"] for p in frozen),
                       resolution=bed.shape[0],bytes=size,restored=hit)
    if broad:
        # Persist fine discharge alone. A resumed pass adds coarse flow exactly once.
        state[3][:] += broad*resample(flow,len(bed))
    return state
