"""Portable height, point, material and mesh packages. X east, Y up, Z south."""
import base64
import io
import json
import re
import time
import zipfile

import numpy as np
from PIL import Image

from .features import FeatureError
from .graph import PORTS
from .terrain import evaluate, encode, output, transform, unit


def ground_width(graph, fallback):
    """Horizontal size in metres: world cell, real area recorded on its height file, or the export option."""
    if graph.get("world"):
        return graph["world"]["width"]
    for node in graph["nodes"]:
        if node["op"]=="heightfile" and node.get("width_m"):
            return float(node["width_m"])
    return fallback


PHOTO_LIMIT=8193


def native_photo(graph):
    """The original photo when the output is a plain photo over the relief (surfaceYL fed by textureFile at 100%,
    no mask). Real-map areas carry photos up to 8x the height grid; the export keeps them instead of the grid size."""
    if graph.get("world"):
        return None
    node=graph["nodes"][graph["output"]]
    if node["op"]!="surfaceYL" or node.get("bypass") or node.get("amount",100)!=100 or "mask" in node or "b" not in node:
        return None
    texture=graph["nodes"][node["b"]]
    if texture["op"]!="textureFile" or texture.get("bypass") or texture.get("amount",100)!=100 or not texture.get("image"):
        return None
    try:
        with Image.open(io.BytesIO(base64.b64decode(texture["image"])),formats=["PNG","JPEG"]) as image:
            if image.width*image.height>16777216:
                return None
            return np.asarray(image.convert("RGB"))
    except (ValueError,OSError):
        return None


def write_float(z,name,field,formats,pixel=None,origin=(0,0)):
    """The same values as 32-bit floats, in the formats asked for."""
    from . import exchange
    for kind,suffix,write in (("exr",".exr",exchange.write_exr),("tiff",".tif",exchange.write_tiff)):
        if kind in formats:
            with z.open(name+suffix,"w") as stream:
                write(stream,field,"YmirLand") if kind=="exr" else write(stream,field,pixel,origin)


def write_layers(z,graph,fields,extent,formats=(),pixel=None):
    """The other nodes marked for export, cut to the same region: 16-bit heights and masks, 8-bit textures."""
    listed=[]
    for index,field in fields.items():
        node=graph["nodes"][index]
        kind=PORTS[node["op"]][0]
        name=re.sub(r"[^a-z0-9]+","-",(node.get("label") or node["op"].removesuffix("YL")).lower()).strip("-") or "node"
        entry={"file":f"layers/{index+1:02d}-{name[:40]}.png","node":index+1,"op":node["op"],
               "kind":{"h":"height","m":"mask","t":"texture"}[kind]}
        x,y,side=(round(v*(len(field)-1)) for v in extent)
        field=field[y:y+side+1,x:x+side+1]
        if kind=="t":
            pixels=np.rint(np.clip(field,0,1)*255).astype(np.uint8)
        else:
            low,high=(float(field.min()),float(field.max())) if kind=="h" else (0.,1.)
            if kind=="h":
                entry.update(min_m=low,max_m=high)
            pixels=np.rint(np.clip((field-low)/max(high-low,1e-6),0,1)*65535).astype(np.uint16)
        z.writestr(entry["file"],base64.b64decode(encode(Image.fromarray(pixels))))
        if kind!="t":
            write_float(z,entry["file"].removesuffix(".png"),field,formats,pixel and pixel/(len(fields[index])-1),
                        (x*(pixel or 0)/(len(fields[index])-1),y*(pixel or 0)/(len(fields[index])-1)))
        listed.append(entry)
    return listed


def files(doc, profile="full", extent=None, width=2000, tolerance=0, target="generic", vertical=2048, tiles=0,
          tile_resolution=0, detail=0, formats=(), *, destination=None):
    from .exchange import FORMATS
    if not isinstance(formats,(list,tuple)) or not set(formats)<=set(FORMATS):
        raise FeatureError("Unknown file format")
    if type(detail) is not int or not 0<=detail<=100 or (not tiles and (tile_resolution or detail)):
        raise FeatureError("Invalid Unity refinement options")
    if type(tiles) is not int or tiles not in (0,1,2,4,8,16):
        raise FeatureError("Invalid tile count")
    if target not in ("generic","unreal","houdini","both"):
        raise FeatureError("Unknown export target")
    if target in ("unreal","both") and not 1<=vertical<=100000:
        raise FeatureError("Invalid Landscape vertical range")
    from .build_cost import inputs
    graph,settings=inputs(doc,profile)
    width=ground_width(graph,width)
    start=time.perf_counter()
    mesh_data={}
    marked={i:None for i,n in enumerate(graph["nodes"]) if n.get("export") and i!=graph["output"]}
    # The last map of what covers the ground goes with the Unity tiles, wherever it hangs in the graph.
    used={n.get("a") for n in graph["nodes"] if n["op"]=="landYL"}
    ground=next((i for i in range(len(graph["nodes"])-1,-1,-1) if tiles and graph["nodes"][i]["op"]=="landYL"
                 and "a" in graph["nodes"][i] and i not in used),None)
    wanted={**marked,**({} if ground is None else {ground:None})}
    result=evaluate(graph,render=True,mesh_data=mesh_data,also=wanted,ground=width,**settings)
    marked={i:wanted[i] for i in marked}
    land=None
    if ground is not None:
        from . import landcover
        land=landcover.from_picture(np.rint(np.clip(wanted[ground],0,1)*255))
    del wanted
    manifest={"axes":["east","up","south"],"units":"m","profile":profile,"report":result["report"],
              "source_metadata":[n["credits"] for n in graph["nodes"] if n.get("credits")]}
    # Only inherit the selected height branch. An unused map elsewhere in
    # the graph must never authorize placement on an unrelated terrain.
    source=graph["nodes"][graph["output"]]
    aligned={"surfaceYL","thermal","hydroYL","talusYL","smoothYL","scaleYL","terraces","cacheYL"}
    while source["op"] in aligned and "a" in source:
        source=graph["nodes"][source["a"]]
    if source["op"]=="heightfile" and source.get("credits") and not graph.get("world"):
        try:
            metadata=json.loads(source["credits"])
            if isinstance(metadata,dict) and isinstance(metadata.get("frame_id"),str):
                manifest["frame_id"]=metadata["frame_id"]
        except (TypeError,ValueError):
            pass
    archive=io.BytesIO() if destination is None else destination
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        def save(name,values):
            image=Image.fromarray(np.rint(np.clip(values,0,1)*255).astype(np.uint8))
            z.writestr(name,base64.b64decode(encode(image)))
        z.writestr("project.ymirland",json.dumps(doc,ensure_ascii=False))
        if marked:
            manifest["layers"]=write_layers(z,graph,marked,extent or [0,0,1],formats,width)
        if result["kind"]!="h" and (target!="generic" or tiles):
            raise FeatureError("Select a height output for engine export")
        if result["kind"]!="h":
            save("texture.png" if result["kind"]=="t" else "mask.png",mesh_data["image"])
            if result["kind"]=="m":
                write_float(z,"mask",mesh_data["field"],formats,width/(len(mesh_data["field"])-1))
        else:
            field=mesh_data.pop("field")
            world=graph.get("world")
            continuous=False
            if world:
                width=world["width"]
                field=mesh_data.pop("world_field")
                continuous=graph["nodes"][graph["output"]]["op"] in ("ridges","noise")
            size=len(field)
            x,y,side=extent or [0,0,1]
            if not (0<=x<1 and 0<=y<1 and 0<side<=1 and x+side<=1 and y+side<=1):
                raise FeatureError("Region must fit inside the terrain")
            j,i,steps=[round(v*(size-1)) for v in (x,y,side)]
            if steps!=size-1:
                manifest.pop("frame_id",None)
            if steps<2:
                raise FeatureError("Region too small")
            j,i=min(j,size-1-steps),min(i,size-1-steps)
            crop=np.s_[i:i+steps+1,j:j+steps+1]
            field=field[crop]
            if world:
                manifest["world"]={**world,"origin_east_south_m":[world["x"]*width,world["z"]*width],
                                   "full_cell":steps==size-1,"continuous":continuous,
                                   "range_m":settings.get("relief",600)}
            pixel=width/(size-1)
            origin=[j*pixel,i*pixel]
            manifest.update({"pixel_m":pixel,"origin_xz":origin,"side_pixels":steps+1,
                             "min_m":float(field.min()),"max_m":float(field.max())})
            z.writestr("height.png",base64.b64decode(output(field)["png"]))
            z.writestr("height.r16",np.rint(unit(field)*65535).astype("<u2").tobytes())
            buffer=io.BytesIO()
            np.save(buffer,field,allow_pickle=False)
            z.writestr("height.npy",buffer.getvalue())
            write_float(z,"height",field,formats,pixel,origin)
            image=mesh_data.pop("image",None)
            photo=native_photo(graph) if image is not None else None
            if photo is not None and min(photo.shape[:2])>size:
                # Same frame as the height crop, at the photo's own resolution.
                rows,cols=((np.array([i,i+steps])*(photo.shape[0]-1)/(size-1)).round().astype(int),
                           (np.array([j,j+steps])*(photo.shape[1]-1)/(size-1)).round().astype(int))
                albedo=photo[rows[0]:rows[1]+1,cols[0]:cols[1]+1]
                if max(albedo.shape[:2])>PHOTO_LIMIT:
                    albedo=np.asarray(Image.fromarray(albedo).resize((PHOTO_LIMIT,PHOTO_LIMIT),Image.Resampling.LANCZOS))
                manifest["base_color_side"]=len(albedo)
                stream=io.BytesIO()
                Image.fromarray(albedo).save(stream,format="PNG")
                z.writestr("base-color.png",stream.getvalue())
                del stream
            else:
                albedo=(np.rint(np.clip(image[crop],0,1)*255).astype(np.uint8)/np.float32(255) if image is not None else transform("colorYL",field,None,None,50,manifest["world"]["range_m"] if continuous else None))
                save("base-color.png",albedo)
            if tiles:
                from .tiles import write_tiles
                write_tiles(z,manifest,field,albedo,tiles,tile_resolution,detail,settings.get("seed",42))
                if land is not None:
                    side=(landcover.tile_side(steps*pixel/tiles,tiles)-1)*tiles+1
                    landcover.write_tiles(z,landcover.sample(land[i:i+steps+1,j:j+steps+1],side),tiles)
                    del land
            del buffer,image
            if "glb" not in formats:
                del albedo
            from . import shading
            normals=shading.normals(field,pixel)
            save("normal-opengl.png",normals*.5+.5)
            slope=1-normals[...,2]
            del normals
            occlusion,rough=shading.visibility(field,pixel),.55+.4*slope
            save("occlusion.png",occlusion)
            save("roughness.png",rough)
            save("metallic.png",np.zeros_like(field))
            snow=np.clip((unit(field)-.68)*5,0,1)*(1-slope)
            weights=np.stack([1-slope-snow,slope,snow],axis=2)
            rounded=np.rint(weights*255).astype(np.int16)
            largest=rounded.argmax(axis=2)
            for k in range(3):
                rounded[:,:,k]+=np.where(largest==k,255-rounded.sum(axis=2),0).astype(np.int16)
            del weights,largest,snow,slope
            for k,name in enumerate(("soil","rock","snow")):
                save("weights/"+name+".png",rounded[:,:,k]/255)
            if target!="generic":
                from .bridges import write_bridges
                write_bridges(z,manifest,field,rounded,target,vertical)
                if target in ("houdini","both"):
                    from .library import FORMAT,check
                    name=(doc.get("name") or "Terrain").strip()[:64].strip() or "Terrain"
                    terrain={"seed":42,"size":513,"roughness":60,"relief":600,"erosion":4,
                             **doc.get("terrain",{}),**settings}
                    collection={"format":FORMAT,"presets":[{"name":name,"graph":graph,"terrain":terrain}]}
                    try:
                        check(collection)
                    except FeatureError as exc:
                        manifest["houdini"]["preset_error"]=str(exc)
                    else:
                        z.writestr("houdini/terrain.library.json",json.dumps(collection,ensure_ascii=False))
                        manifest["houdini"]["preset"]={"name":name,"domain":"uncropped"}
            del rounded
            from .mesh import adaptive, spatial_error, write_dense_ply
            shift=None
            if "shift" in mesh_data:
                shift=mesh_data["shift"][crop]*width
                east,south=mesh_data["direction"]
                manifest["displacement"]={"direction_xz":[east,south],"max_m":float(shift.max()),
                                          "files":["terrain.obj","terrain.usda","points.xyz","terrain-full.ply"],
                                          "full_grid_vertices":len(field)**2}
                with z.open("terrain-full.ply","w") as stream:
                    write_dense_ply(stream,field,origin,pixel,shift,mesh_data["direction"])
                save("lateral-distance.png",shift/(.25*width))
                manifest["displacement"]["white_m"]=width*.25
            if tolerance:
                rows,cols,error = adaptive(field,tolerance,shift=shift)
            else:
                rows=cols=np.linspace(0,steps,min(129,len(field)),dtype=int)
                error=float(spatial_error(field,rows,cols,shift).max())
            if "glb" in formats:
                from .exchange import GLB_SIDE,write_glb
                across=(rows,cols) if tolerance else (np.linspace(0,steps,min(GLB_SIDE,len(field)),dtype=int),)*2
                with z.open("terrain.glb","w") as stream:
                    manifest["glb"]=write_glb(stream,field,*across,origin,pixel,
                                              albedo if albedo.dtype!=np.uint8 else albedo/np.float32(255),occlusion,rough,shift,
                                              mesh_data.get("direction",(0,0)))
                del albedo
            del occlusion,rough
            manifest["mesh"]={"adaptive":bool(tolerance),"max_error_m":error,"target_m":tolerance,
                              "target_met":error<=tolerance if tolerance else None,
                              "rows":len(rows),"columns":len(cols)}
            def number(value):
                return f"{float(value):.9f}".rstrip("0").rstrip(".")
            def vertex(u,v):
                x,z = origin[0]+u*pixel,origin[1]+v*pixel
                if shift is not None:
                    x += east*shift[v,u]
                    z += south*shift[v,u]
                return f"{number(x)} {number(field[v,u])} {number(z)}"
            vertices=[vertex(u,v) for v in rows for u in cols]
            z.writestr("points.xyz","\n".join(vertices)+"\n")
            mesh=["v "+line for line in vertices]
            uv=[f"{number(u/steps)} {number(1-v/steps)}" for v in rows for u in cols]
            mesh.extend("vt "+pair for pair in uv)
            triangles=[]
            n=len(cols)
            for row in range(len(rows)-1):
                for col in range(n-1):
                    a=row*n+col
                    for tri in ((a,a+n,a+1),(a+1,a+n,a+n+1)):
                        triangles.append(tri)
                        mesh.append("f "+" ".join(f"{v+1}/{v+1}" for v in tri))
            z.writestr("terrain.obj","\n".join(mesh)+"\n")
            def tuples(lines):
                return ", ".join("("+line.replace(" ",", ")+")" for line in lines)
            stage = [
                "#usda 1.0", "(", '    defaultPrim = "Terrain"', '    upAxis = "Y"',
                "    metersPerUnit = 1", ")", 'def Mesh "Terrain"', "{",
                '    uniform token subdivisionScheme = "none"',
                "    point3f[] points = ["+tuples(vertices)+"]",
                "    int[] faceVertexCounts = ["+", ".join(["3"]*len(triangles))+"]",
                "    int[] faceVertexIndices = ["+", ".join(str(i) for tri in triangles for i in tri)+"]",
                "    texCoord2f[] primvars:st = ["+tuples(uv)+"] (",
                '        interpolation = "vertex"', "    )", "}", ""]
            z.writestr("terrain.usda","\n".join(stage))
        manifest["seconds"]=round(time.perf_counter()-start,3)
        z.writestr("manifest.json",json.dumps(manifest,ensure_ascii=False,indent=2))
    if destination is None:
        return archive.getvalue()
