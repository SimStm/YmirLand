"""Engine-specific deliverables, computed from the same cropped grid as the OBJ."""
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image

from .features import FeatureError


ROOT = Path(__file__).resolve().parents[1]/"engine"


def sample(a, side):
    # Match first and last vertices exactly, including shared tile edges.
    coords = np.linspace(0,len(a)-1,side)
    lo = coords.astype(int)
    hi = np.minimum(len(a)-1,lo+1)
    t = (coords-lo).astype(np.float32)
    tmp = a[:,lo]*(1-t)+a[:,hi]*t
    return tmp[lo,:]*(1-t[:,None])+tmp[hi,:]*t[:,None]


def write_bridges(archive,manifest,field,weights,target,vertical):
    def emit(folder,name,info):
        archive.writestr(folder+"/"+name+".json",json.dumps(info,indent=2))
        archive.write(ROOT/folder/(name+".py"),folder+"/"+name+".py")
        archive.write(ROOT/folder/"README.md",folder+"/README.md")
        archive.write(ROOT/"LICENSE.md",folder+"/LICENSE.md")
        manifest[folder]=info

    width=manifest["pixel_m"]*(len(field)-1)
    x,z=manifest["origin_xz"]
    if target in ("unreal","both"):
        # 63 quads per section. Keep origin and encoding stable across edits.
        side=min((64,127,253,505,1009,2017),key=lambda n:abs(len(field)-n))
        scale=vertical*100/256
        if field.min() < -vertical or field.max()>vertical:
            raise FeatureError(f"Landscape exceeds ±{vertical} m. Increase the vertical range.")
        heights=sample(field,side)
        code=np.rint(heights*(32768/vertical)+32768).clip(0,65535).astype("<u2")
        archive.writestr("unreal/height.r16",code.tobytes())
        # Cumulative rounding preserves unit coverage even on fractional boundaries.
        first=sample(weights[:,:,0].astype(np.float32),side)
        second=sample(weights[:,:,1].astype(np.float32),side)
        bounds=np.rint(first+second).clip(0,255)
        for name,data in zip(("soil","rock","snow"),(np.rint(first),bounds-np.rint(first),255-bounds)):
            image=io.BytesIO()
            Image.fromarray(data.astype(np.uint8)).save(image,format="PNG")
            archive.writestr("unreal/"+name+".png",image.getvalue())
        emit("unreal","landscape",{"version":1,"vertices":side,"section_quads":63,
             "sections_per_component_axis":1 if side<=127 else 2,
             "components_per_axis":(side-1)//(63 if side<=127 else 126),
             "scale_xyz_cm":[width*100/(side-1)]*2+[scale],
             "first_vertex_cm":[x*100,z*100,0],"center_cm":[(x+width/2)*100,(z+width/2)*100,0],
             "vertical_m":vertical,"axes":["east","south","up"],"layers":["soil","rock","snow"]})
    if target in ("houdini","both"):
        archive.write(ROOT/"houdini"/"preset_cook.py","houdini/preset_cook.py")
        for i,name in enumerate(("soil","rock","snow")):
            buf=io.BytesIO()
            np.save(buf,weights[:,:,i].astype(np.float32)/255,allow_pickle=False)
            archive.writestr("houdini/"+name+".npy",buf.getvalue())
        emit("houdini","heightfield",{"version":1,"resolution":len(field),"spacing":manifest["pixel_m"],
             "origin_xz":[x,z],"layers":["height","soil","rock","snow"],"axes":["east","up","south"]})
