"""MIT. Python SOP adapter for YmirLand terrain bundles. Requires NumPy."""
import json
from pathlib import Path
import struct
import zlib

import numpy as np


def load(folder):
    folder=Path(folder)
    spec=json.loads((folder/"heightfield.json").read_text(encoding="utf8"))
    if spec["version"]!=1 or not 3<=spec["resolution"]<=2049 or not 0<spec["spacing"]<=1000000:
        raise ValueError("Unsupported grid")
    layers={}
    for name in ("height","soil","rock","snow"):
        path=(folder.parent if name=="height" else folder)/(name+".npy")
        field=np.load(path,allow_pickle=False)
        if field.shape!=(spec["resolution"],)*2 or not np.isfinite(field).all():
            raise ValueError("Invalid layer "+name)
        layers[name]=field.astype(np.float32,copy=False)
    return spec,layers


def mapping(volume,spec):
    """Find voxel directions from sample centres, including transposed or reversed ZX planes."""
    side=spec["resolution"]
    resolution=tuple(volume.resolution())
    if sorted(resolution)!=[1,side,side]:
        raise ValueError("Resolution mismatch")
    origin=np.asarray(volume.indexToPos((0,0,0)),dtype=float)
    axes=[]
    for axis,length in enumerate(resolution):
        if length==1:
            continue
        end=[0,0,0]
        end[axis]=length-1
        vector=(np.asarray(volume.indexToPos(tuple(end)))-origin)/(length-1)/spec["spacing"]
        major=int(np.argmax(np.abs(vector)))
        direction=np.sign(vector[major])
        if direction==0 or major==1 or not np.allclose(vector,np.eye(3)[major]*direction,atol=.0001):
            raise ValueError("Spacing mismatch or rotated grid")
        axes.append((major,direction))
    if axes[0][0]==axes[1][0]:
        raise ValueError("Degenerate grid")
    return axes


def orient(field,axes,reverse=False):
    flip=tuple(i for i,(_,sign) in enumerate(reversed(axes)) if sign<0)
    transpose=axes[0][0]==2
    if reverse:
        field=np.flip(field,axis=flip)
    if transpose:
        field=field.T
    return field if reverse else np.flip(field,axis=flip)


def update(geo,folder):
    """Update existing named scalar volumes in place without replacing other geometry."""
    spec,layers=load(folder)
    pending=[]
    for prim in geo.prims():
        if not hasattr(prim,"setAllVoxelsFromString"):
            continue
        name=prim.attribValue("name")
        if name in layers:
            axes=mapping(prim,spec)
            pending.append((name,prim,orient(layers[name],axes).tobytes()))
    if not any(name=="height" for name,_,_ in pending):
        raise ValueError("No height volume found")
    for _,prim,data in pending:
        prim.setAllVoxelsFromString(data)
    return [name for name,_,_ in pending]


def create(geo,folder):
    """Create four named Houdini scalar volumes in an empty Python SOP."""
    import hou
    spec,layers=load(folder)
    if geo.prims() or geo.points():
        raise ValueError("Use an empty SOP or call update")
    x,z=spec["origin_xz"]
    n=spec["resolution"]
    step=spec["spacing"]
    half=step/2
    bounds=hou.BoundingBox(x-half,-half,z-half,x+n*step-half,half,z+n*step-half)
    if geo.findPrimAttrib("name") is None:
        geo.addAttrib(hou.attribType.Prim,"name","")
    for name,field in layers.items():
        volume=geo.createVolume(n,1,n,bounds)
        volume.setAttribValue("name",name)
        volume.setAllVoxelsFromString(orient(field,mapping(volume,spec)).tobytes())


def write_mask(volume,folder,path):
    """Write a painted Houdini layer as a grayscale PNG accepted by Mask file."""
    spec,_=load(folder)
    n=spec["resolution"]
    field=np.frombuffer(volume.allVoxelsAsString(),dtype=np.float32).reshape(n,n)
    values=orient(field,mapping(volume,spec),reverse=True)
    if not np.isfinite(values).all():
        raise ValueError("Non-finite mask")
    pixels=np.rint(np.clip(values,0,1)*255).astype(np.uint8)
    def chunk(tag,payload):
        return struct.pack(">I",len(payload))+tag+payload+struct.pack(">I",zlib.crc32(tag+payload))
    header=struct.pack(">IIBBBBB",n,n,8,0,0,0,0)
    rows=b"".join(bytes([0])+row.tobytes() for row in pixels)
    with Path(path).open("xb") as out:
        out.write(bytes.fromhex("89504e470d0a1a0a")+chunk(b"IHDR",header)+chunk(b"IDAT",zlib.compress(rows))+chunk(b"IEND",b""))
