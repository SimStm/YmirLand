"""Unity terrain grid split in sample space, columns east and rows south."""
import functools
import io
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

from .features import FeatureError


LARGEST=32768  # intervals along one side of the whole grid


def tile_quads(intervals,count):
    return min((32,64,128,256,512,1024,2048,4096),key=lambda q:abs(q*count-intervals))


def unity_package():
    """The files of the Unity package that go into an export: (name, path)."""
    root=Path(__file__).resolve().parents[1]/"engine"/"unity"
    for path in sorted(root.rglob("*")):
        # Everything but the tests: a list of extensions once left the shaders and the ground textures out.
        name=path.relative_to(root).as_posix()
        if path.is_file() and name.split("/")[0] not in ("Tests","Tests.meta"):
            yield name,path


@functools.cache
def unity_package_bytes():
    return sum(path.stat().st_size for _,path in unity_package())


def resolution(intervals,count,requested):
    if type(requested) is not int or requested and (not count or requested not in (33,65,129,257,513,1025,2049,4097)):
        raise FeatureError("Choose a Unity grid and a supported tile resolution")
    if count*((requested or 1)-1)>LARGEST:
        raise FeatureError(f"{count} x {count} tiles of {requested} make a grid of {count*(requested-1)+1} samples a side. "
                           f"The largest is {LARGEST+1}: choose fewer tiles or fewer samples.")
    return requested or tile_quads(intervals,count)+1


def colour_side(samples):
    """Picture side of a tile: the power of two nearest to its samples. Engines compress no other size with mip levels."""
    return min(4096,2**round(math.log2(max(samples,32))))


def interpolate(source,x,y):
    """Sample a window with identical arithmetic for each occurrence of a shared vertex."""
    x0,y0=x.astype(int),y.astype(int)
    x1,y1=np.minimum(x0+1,len(source)-1),np.minimum(y0+1,len(source)-1)
    u,v=(x-x0).astype(np.float32),(y-y0).astype(np.float32)[:,None]
    def row(indices):
        return source[indices[:,None],x0]*(1-u)+source[indices[:,None],x1]*u
    return row(y0)*(1-v)+row(y1)*v


def lattice(x,y,seed,anchor=True):
    # Integer mixing makes each midpoint independent of tile size and traversal order.
    i=x.astype(np.uint32)
    j=y.astype(np.uint32)[:,None]
    a=i*0x9e3779b1 ^ j*0x85ebca77 ^ np.uint32(seed)
    a=(a^(a>>16))*0x7feb352d
    a=(a^(a>>15))*0x846ca68b
    a^=a>>16
    values=(a>>8).astype(np.float32)*(1/8388608)-1
    if anchor:
        values[(i%2==0)&(j%2==0)]=0
    return values


def relief_detail(x,y,ratio,seed):
    """Fractal displacement on nested lattices. Every original vertex has zero displacement."""
    result=np.zeros((len(y),len(x)),np.float32)
    frequency=2
    amplitude=1.
    while frequency<=ratio:
        xf,yf=x*frequency,y*frequency
        ix,iy=xf.astype(int),yf.astype(int)
        u,v=(xf-ix).astype(np.float32),(yf-iy).astype(np.float32)[:,None]
        u=u*u*(3-2*u)
        v=v*v*(3-2*v)
        key=seed+frequency
        def row(indices):
            return lattice(ix,indices,key)*(1-u)+lattice(ix+1,indices,key)*u
        result+=(row(iy)*(1-v)+row(iy+1)*v)*amplitude
        frequency*=2
        amplitude*=.52
    return result


def window(field,albedo,info,row,col,amplitude=None):
    n=info["resolution"]
    m=info.get("colorResolution",n)
    ratio=(info["side"]-1)/(len(field)-1)
    x=(np.arange(n)+col*(n-1))*(len(field)-1)/(info["side"]-1)
    codes=np.empty((n,n),dtype="<u2")
    low,span=info["baseY"],info["height"]
    for start in range(0,n,128):
        strip=slice(start,min(start+128,n))
        y=(np.arange(start,strip.stop)+row*(n-1))*(len(field)-1)/(info["side"]-1)
        h=interpolate(field,x,y)
        if info["detail"] and ratio>=2:
            spread=interpolate(amplitude,x,y)
            noise=relief_detail(x+info["offsetX"],y+info["offsetY"],ratio,info["seed"])
            h+=noise*spread*(info["detail"]*.003)
        codes[strip]=np.rint((h-low)*(65535/span)).clip(0,65535)
    # Colours have their own grid: the height grid, or a finer one from a native photo (uint8).
    scale=1 if albedo.dtype==np.uint8 else 255
    total=(m-1)*info["columns"]+1
    colors=np.empty((m,m,3),dtype=np.uint8)
    x=(np.arange(m)+col*(m-1))*(len(albedo)-1)/(total-1)
    for start in range(0,m,128):
        strip=slice(start,min(start+128,m))
        y=(np.arange(start,strip.stop)+row*(m-1))*(len(albedo)-1)/(total-1)
        for k in range(3):
            colors[strip,:,k]=np.rint(interpolate(albedo[:,:,k],x,y)*scale).clip(0,255)
    return codes,colors


def write_tiles(archive,manifest,field,albedo,count,requested=0,detail=0,seed=42,written=lambda:None):
    """``field`` and ``albedo`` are read a strip at a time, so they may be files on disk larger than the memory.
    ``written`` is called after each tile."""
    quads=resolution(len(field)-1,count,requested)-1
    side=quads*count+1
    width=(len(field)-1)*manifest["pixel_m"]
    spacing=width/(side-1)
    x,south=manifest["origin_xz"]
    low=manifest["min_m"]
    height=max(manifest["max_m"]-low,1e-6)
    if detail and side-1<2*(len(field)-1):
        raise FeatureError("Procedural detail requires at least twice the source grid intervals")
    info={"version":1,"columns":count,"rows":count,"resolution":quads+1,"tileSize":width/count,
          "originX":x,"originZ":-south-width,"baseY":low,"height":height,
          "spacing":spacing,"sourceSide":len(field),"side":side,"rowOrder":"north-to-south",
          "seed":seed,"detail":detail,"encoding":"uint16-le","credits":manifest["source_metadata"]}
    info["frameId"]=manifest.get("frame_id","")
    info["colorResolution"]=colour_side((len(albedo)-1)//count+1 if len(albedo)>len(field) else quads+1)
    info.update(offsetX=round(x/manifest["pixel_m"]),offsetY=round(south/manifest["pixel_m"]))
    if "world" in manifest:
        world=manifest["world"]
        info.update(worldMode=True,cellX=world["x"],cellSouth=world["z"],cellWidth=world["width"],
                    fullCell=world["full_cell"])
        if world["continuous"]:
            info.update(baseY=0,height=world["range_m"])
    amplitude=None
    if detail:
        # Continuous slope envelope avoids a change in amplitude across coarse cell edges.
        dy,dx=np.gradient(field)
        amplitude=np.hypot(dy,dx)
        if manifest.get("world",{}).get("continuous"):
            # Avoid one-sided gradients from different neighborhoods on a shared border.
            amplitude[[0,-1],:]=0
            amplitude[:,[0,-1]]=0
        del dy,dx
    for row in range(count):
        for col in range(count):
            codes,colors=window(field,albedo,info,row,col,amplitude)
            prefix=f"unity/tiles/{col}_{row}"
            archive.writestr(prefix+".r16",codes.tobytes())
            stream=io.BytesIO()
            Image.fromarray(colors).save(stream,format="PNG")
            archive.writestr(prefix+".png",stream.getvalue())
            del codes,colors,stream
            written()
    manifest["unity"]=info
    archive.writestr("unity/terrain.json",json.dumps(info,indent=2,ensure_ascii=False))
    for name,path in unity_package():
        archive.write(path,"unity/Package/"+name)
