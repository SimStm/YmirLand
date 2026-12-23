"""Files for other programs: OpenEXR and 32-bit TIFF heights, and a glTF binary (.glb) with its material.

Written from the public descriptions of the formats (openexr.com, TIFF 6.0, OGC GeoTIFF, Khronos glTF 2.0). Heights and
masks keep every digit: no 16-bit steps, no range to remember.
"""
import io
import json
import struct
import zlib

import numpy as np
from PIL import Image

FORMATS = ("exr", "tiff", "glb")
GLB_SIDE = 513       # vertices per side of the uniform mesh; the normal map carries what is finer
PICTURE_SIDE = 4097  # pixels per side of its pictures, at most


def write_exr(stream, field, comment=""):
    """One float channel, Y, in ZIP blocks of 16 lines."""
    n, m = field.shape

    def attribute(name, kind, data):
        return name.encode()+b"\0"+kind.encode()+b"\0"+struct.pack("<i", len(data))+data

    window = struct.pack("<4i", 0, 0, m-1, n-1)
    head = struct.pack("<2i", 20000630, 2)
    head += attribute("channels", "chlist", b"Y\0"+struct.pack("<iB3x2i", 2, 0, 1, 1)+b"\0")
    if comment:
        head += attribute("comments", "string", comment.encode())
    head += (attribute("compression", "compression", b"\3")+attribute("dataWindow", "box2i", window)
             + attribute("displayWindow", "box2i", window)+attribute("lineOrder", "lineOrder", b"\0")
             + attribute("pixelAspectRatio", "float", struct.pack("<f", 1))
             + attribute("screenWindowCenter", "v2f", struct.pack("<2f", 0, 0))
             + attribute("screenWindowWidth", "float", struct.pack("<f", 1))+b"\0")
    blocks = []
    for top in range(0, n, 16):
        raw = np.frombuffer(field[top:top+16].astype("<f4").tobytes(), np.uint8)
        # Bytes of even places first, then the odd ones, each as the difference from the one before.
        apart = np.concatenate((raw[::2], raw[1::2]))
        steps = apart.copy()
        steps[1:] = apart[1:]-apart[:-1]+np.uint8(128)
        packed = zlib.compress(steps.tobytes(), 4)
        blocks.append((top, packed if len(packed) < len(raw) else raw.tobytes()))
    place = len(head)+8*len(blocks)
    table = []
    for _, data in blocks:
        table.append(place)
        place += 8+len(data)
    stream.write(head+struct.pack(f"<{len(table)}Q", *table))
    for top, data in blocks:
        stream.write(struct.pack("<2i", top, len(data))+data)


def read_exr(data):
    """The first of Y, R or the only channel of a flat scan-line file without compression or with ZIP."""
    magic, version = struct.unpack_from("<2i", data)
    if magic != 20000630 or version & 0xff != 2 or version & 0x1a00:
        raise ValueError("only flat scan-line EXR files are read")
    at, info = 8, {}
    while data[at]:
        name, at = data[at:data.index(b"\0", at)].decode(), data.index(b"\0", at)+1
        at = data.index(b"\0", at)+1
        size, = struct.unpack_from("<i", data, at)
        info[name] = data[at+4:at+4+size]
        at += 4+size
    at += 1
    x0, y0, x1, y1 = struct.unpack("<4i", info["dataWindow"])
    m, n = x1-x0+1, y1-y0+1
    if not (1 < m <= 16385 and 1 < n <= 16385 and m*n <= 8193*8193):
        raise ValueError("the grid is too large (8193 x 8193)")
    lines = {0: 1, 2: 1, 3: 16}.get(info["compression"][0])
    if lines is None:
        raise ValueError("save the EXR file without compression or with ZIP")
    channels, p, left = {}, 0, 0
    while info["channels"][p]:
        end = info["channels"].index(b"\0", p)
        kind = np.dtype(("<u4", "<f2", "<f4")[struct.unpack_from("<i", info["channels"], end+1)[0]])
        if struct.unpack_from("<2i", info["channels"], end+9) != (1, 1):
            raise ValueError("a channel of the EXR file has another size")
        channels[info["channels"][p:end].decode()] = left, kind
        left += kind.itemsize*m
        p = end+17
    offset, kind = next((channels[k] for k in ("Y", "R", "height", "Height", "Z") if k in channels), next(iter(channels.values())))
    out = np.empty((n, m), np.float32)
    for block in range(-(-n//lines)):
        start, = struct.unpack_from("<Q", data, at+8*block)
        y, size = struct.unpack_from("<2i", data, start)
        y -= y0
        rows = min(lines, n-y)
        if not 0 <= y < n:
            raise ValueError("the EXR file is damaged")
        body = data[start+8:start+8+size]
        if size < rows*left:
            unpacker = zlib.decompressobj()
            steps = np.frombuffer(unpacker.decompress(body, rows*left), np.uint8)
            apart = np.cumsum(steps.astype(np.int64)-128).astype(np.int64)+128
            body = np.empty(len(steps), np.uint8)
            half = (len(steps)+1)//2
            body[::2], body[1::2] = (apart[:half] & 255), (apart[half:] & 255)
            body = body.tobytes()
        for k in range(rows):
            out[y+k] = np.frombuffer(body, kind, m, k*left+offset)
    return out


def write_tiff(stream, field, pixel=None, origin=(0, 0)):
    """32-bit floats with, for heights, the metres per sample (GeoTIFF, local coordinates: x east, y north)."""
    from PIL.TiffImagePlugin import ImageFileDirectory_v2
    tags = ImageFileDirectory_v2()
    if pixel:
        for tag, kind, value in ((33550, 12, (pixel, pixel, 0.)), (33922, 12, (0., 0., 0., origin[0], -origin[1], 0.)),
                                 # projected, value at the point, user-defined system in metres
                                 (34735, 3, (1, 1, 0, 4, 1024, 0, 1, 1, 1025, 0, 1, 2, 3072, 0, 1, 32767, 3076, 0, 1, 9001))):
            tags.tagtype[tag] = kind
            tags[tag] = value
    buffer = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(field, np.float32)).save(buffer, "TIFF", compression="tiff_adobe_deflate", tiffinfo=tags)
    stream.write(buffer.getvalue())


def unit_vectors(v):
    return v/np.maximum(np.sqrt((v*v).sum(-1, keepdims=True)), 1e-9)


def write_glb(stream, field, rows, cols, origin, pixel, albedo, occlusion, roughness, shift=None, direction=(0, 0)):
    """The mesh with smooth normals, and a normal map with the relief that is finer than its triangles."""
    n = len(field)
    cols, rows = np.asarray(cols), np.asarray(rows)
    x = np.repeat((origin[0]+cols*pixel)[None], len(rows), 0).astype(np.float64)
    z = np.repeat((origin[1]+rows*pixel)[:, None], len(cols), 1).astype(np.float64)
    y = field[np.ix_(rows, cols)]
    if shift is not None:
        aside = shift[np.ix_(rows, cols)]
        x, z = x+direction[0]*aside, z+direction[1]*aside
    points = np.stack((x, y, z), -1).astype(np.float32)
    east, south = np.gradient(points, axis=1), np.gradient(points, axis=0)
    normal = unit_vectors(np.cross(south, east))
    tangent = unit_vectors(east-normal*(east*normal).sum(-1, keepdims=True))
    uv = np.stack(np.meshgrid((cols+.5)/n, (rows+.5)/n), -1).astype(np.float32)
    corner = (np.arange(len(rows)-1)[:, None]*len(cols)+np.arange(len(cols)-1)).ravel()
    w = len(cols)
    faces = np.stack((corner, corner+w, corner+1, corner+1, corner+w, corner+w+1), 1).astype(np.uint32)

    step = max(1, -(-(n-1)//(PICTURE_SIDE-1)))
    thin = np.s_[::step, ::step]

    def picture(values):
        b = io.BytesIO()
        Image.fromarray(np.rint(np.clip(values, 0, 1)*255).astype(np.uint8)).save(b, "PNG", compress_level=4)
        return b.getvalue()

    pictures = [("base-color", picture(albedo[::max(1, step*len(albedo)//n), ::max(1, step*len(albedo)//n)])),
                ("occlusion-roughness-metallic", picture(np.stack((occlusion[thin], roughness[thin], np.zeros_like(roughness[thin])), -1)))]
    if shift is None:
        pictures.append(("normal", picture(fine_normals(field, pixel, step, rows, cols, normal, tangent)*.5+.5)))

    views, accessors, body = [], [], bytearray()

    def view(data, target=None):
        body.extend(b"\0"*(-len(body) % 4))
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": len(data), **({"target": target} if target else {})})
        body.extend(data)
        return len(views)-1

    def accessor(values, kind, component, target, **limits):
        accessors.append({"bufferView": view(values.tobytes(), target), "componentType": component, "type": kind,
                          "count": len(values) if kind != "SCALAR" else values.size, **limits})
        return len(accessors)-1

    flat = points.reshape(-1, 3)
    four = np.concatenate((tangent.reshape(-1, 3), np.ones((len(flat), 1))), 1)
    attributes = {
        "POSITION": accessor(flat, "VEC3", 5126, 34962, min=flat.min(0).tolist(), max=flat.max(0).tolist()),
        "NORMAL": accessor(normal.reshape(-1, 3).astype("<f4"), "VEC3", 5126, 34962),
        "TANGENT": accessor(four.astype("<f4"), "VEC4", 5126, 34962),
        "TEXCOORD_0": accessor(uv.reshape(-1, 2), "VEC2", 5126, 34962)}
    indices = accessor(faces.ravel(), "SCALAR", 5125, 34963)
    images = [{"name": name, "mimeType": "image/png", "bufferView": view(data)} for name, data in pictures]
    material = {"name": "Terrain", "pbrMetallicRoughness": {
        "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}, "metallicFactor": 0, "roughnessFactor": 1},
        "occlusionTexture": {"index": 1}, **({"normalTexture": {"index": 2}} if len(images) > 2 else {})}
    body.extend(b"\0"*(-len(body) % 4))
    scene = {"asset": {"version": "2.0", "generator": "YmirLand"}, "scene": 0, "scenes": [{"nodes": [0]}],
             "nodes": [{"name": "Terrain", "mesh": 0}], "materials": [material],
             "meshes": [{"name": "Terrain", "primitives": [{"attributes": attributes, "indices": indices, "material": 0}]}],
             "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
             "textures": [{"source": k, "sampler": 0} for k in range(len(images))], "images": images,
             "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(body)}]}
    text = json.dumps(scene, separators=(",", ":")).encode()
    text += b" "*(-len(text) % 4)
    stream.write(struct.pack("<4sII", b"glTF", 2, 28+len(text)+len(body))+struct.pack("<I4s", len(text), b"JSON")+text
                 + struct.pack("<I4s", len(body), b"BIN\0"))
    stream.write(bytes(body))
    return {"vertices": len(flat), "triangles": len(faces)*2, "picture_side": len(field[thin])}


def fine_normals(field, pixel, step, rows, cols, normal, tangent):
    """The terrain's own normals, seen from the smooth normals of the mesh."""
    n = len(field)
    side = len(range(0, n, step))
    out = np.empty((side, side, 3), np.float32)
    at = np.arange(0, n, step)

    def between(axis):
        k = np.searchsorted(axis, at, side="right").clip(1, len(axis)-1)
        return k-1, k, ((at-axis[k-1])/(axis[k]-axis[k-1])).astype(np.float32)

    x0, x1, u = between(cols)
    y0, y1, v = between(rows)
    u = u[None, :, None]
    for top in range(0, side, 256):
        part = slice(top, min(top+256, side))
        a, b = max(0, at[part][0]-1), min(n, at[part][-1]+2)
        south, east = np.gradient(field[a:b], pixel)
        south, east = south[at[part]-a][:, at], east[at[part]-a][:, at]
        true = unit_vectors(np.stack((-east, np.ones_like(east), -south), -1))
        w = v[part][:, None, None]

        def mesh(values):
            up, down = values[y0[part]], values[y1[part]]
            return ((up[:, x0]*(1-u)+up[:, x1]*u)*(1-w)+(down[:, x0]*(1-u)+down[:, x1]*u)*w).astype(np.float32)

        base = unit_vectors(mesh(normal))
        along = mesh(tangent)
        along = unit_vectors(along-base*(along*base).sum(-1, keepdims=True))
        for k, axis in enumerate((along, np.cross(base, along), base)):
            out[part, :, k] = (true*axis).sum(-1)
    return out
