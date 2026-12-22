# SPDX-License-Identifier: MIT
import argparse
import json
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix, Vector

parser = argparse.ArgumentParser()
parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[3] / "out/city-kit")
parser.add_argument("--width", type=float, default=9)
parser.add_argument("--depth", type=float, default=7.5)
parser.add_argument("--levels", type=int, default=2)
parser.add_argument("--roof", choices=["flat", "gabled", "hipped", "skillion"], default="gabled")
parser.add_argument("--skip-preview", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
out = args.output.resolve()
assert min(args.width, args.depth) >= 3 and args.levels >= 1

palette = dict(
    facade_brick_red="ac5039",
    facade_plaster_light="f6e3bd",
    facade_concrete="a2abb4",
    facade_glass_curtain="337693",
    window_glass="204157",
    window_frame="283643",
    door_wood="97512a",
    storefront_metal="d1974b",
    roof_tiles_clay="c05330",
    roof_shingles="454456",
    roof_flat_gravel="818490",
    roof_metal_sheet="607c8a",
    industrial_metal_siding="719699",
    trim_concrete="eeeae2",
    window_interior="2b2724",
)
brick, plaster, concrete, curtain, glass, frame, wood, metal, clay, shingles, gravel, sheet, siding, trim, interior = palette
styles = dict(
    residential_lowrise=brick,
    residential_tower=concrete,
    commercial_office=curtain,
    commercial_mixed=plaster,
    industrial=siding,
    house=plaster,
    generic_fallback=concrete,
)
modules = []
checks = []


class Shape:
    def __init__(self):
        self.points = []
        self.faces = []
        self.slots = []
        self.indices = []

    def solid(self, points, faces, material):
        if material not in self.slots:
            self.slots.append(material)
        offset = len(self.points)
        self.points.extend(points)
        for face in faces:
            self.faces.append(tuple(offset + i for i in face))
            self.indices.append(self.slots.index(material))

    def box(self, x, y, z, w, d, h, m):
        assert min(w, d, h) > 0
        self.solid(
            [(x + i * w, y + j * d, z + k * h) for k in range(2) for i, j in [(0, 0), (1, 0), (1, 1), (0, 1)]],
            [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            m,
        )

    def attach(self, part, origin, side):
        for x, y, z in part.points:
            a, b = [(x, y), (-y, x), (-x, -y), (y, -x)][side]
            self.points.append((a + origin[0], b + origin[1], z + origin[2]))
        offset = len(self.points) - len(part.points)
        for face, index in zip(part.faces, part.indices):
            m = part.slots[index]
            if m not in self.slots:
                self.slots.append(m)
            self.faces.append(tuple(offset + i for i in face))
            self.indices.append(self.slots.index(m))


def panel(kind, w, h, lod, base, solid=False):
    p = Shape()
    box = p.box
    if kind in ("floor_trim", "parapet"):
        box(0, 0, 0, w, 0.18, h, trim)
        if not lod:
            box(0, -0.045, h * 0.61, w, 0.06, h * 0.28, frame)
        return p
    shop = kind == "storefront"
    gate = kind == "wall_door" and base == siding
    door = kind == "wall_door"
    balcony = kind == "balcony"
    if kind == "wall_plain":
        box(0, 0, 0, w, 0.14, h, base)
        if base == curtain and not lod:
            for z in (0.05, h - 0.23):
                box(0, -0.065, z, w, 0.08, 0.18, frame)
        if base == siding and not lod:
            for i in range(round(w / 0.3)):
                box(0.12 + i * 0.3, -0.045, 0.02, 0.045, 0.06, h - 0.04, sheet)
        return p
    bottom, top, margin = 0.86, h - 0.45, 0.24
    if base == curtain:
        bottom, top, margin = 0.16, h - 0.18, 0.055
    if base == siding:
        bottom, top = 3.9, 5.4
    if balcony:
        bottom, top = 0.12, 2.68
    if door or shop:
        bottom, top, margin = 0.01, h - 0.38 if shop or gate else 2.42, 0.14
    if door and not gate:
        margin = max(0.18, (w - 1.28) / 2)
    width = w - 2 * margin
    height = top - bottom
    wall = frame if shop else base
    if door or solid:
        # Assembled houses replace this first box with the solid core.
        box(0, 0, 0, w, 0.14, h, wall)
    else:
        box(0, 0, 0, margin, 0.14, h, wall)
        box(w - margin, 0, 0, margin, 0.14, h, wall)
        box(margin, 0, 0, width, 0.14, bottom, wall)
        box(margin, 0, top, width, 0.14, h - top, wall)
    if door:
        box(margin, -0.036, bottom, width, 0.045, height, sheet if gate else wood)
    else:
        # Negative Y faces the street. Keep both layers clear of the house core at Y=0
        # and the retained Unity mass at Y=0.025, including on simplified panels.
        backing_y, pane_y = -0.012, -0.072
        assert pane_y + 0.01 < backing_y and backing_y + 0.008 < 0
        box(margin, backing_y, bottom, width, 0.008, height, interior)
        box(margin, pane_y, bottom, width, 0.01, height, glass)
    if lod:
        return p
    edge = metal if shop or gate else frame
    for x in [margin - 0.037, w - margin - 0.037]:
        box(x, -0.122, bottom, 0.074, 0.134, height, edge)
    for z in [bottom, top - 0.055]:
        box(margin, -0.113, z, width, 0.11, 0.055, edge)
    if gate:
        for i in range(1, 14):
            box(margin, -0.063, bottom + i * height / 14, width, 0.04, 0.035, frame)
    elif door:
        box(margin + 0.12, -0.058, 0.99, width - 0.24, 0.032, 1.21, glass)
        box(margin + 0.055, -0.12, 0.92, 0.038, 0.095, 0.36, metal)
    else:
        count = max(2, round(width / (0.94 if shop or base == curtain else 1.35)))
        for i in range(1, count):
            box(margin + width * i / count - 0.026, -0.106, bottom, 0.052, 0.104, height, edge)
        box(margin, -0.098, top - 0.4, width, 0.096, 0.046, edge)
        if base not in (curtain, siding) and not shop:
            box(margin - 0.055, -0.205, bottom - 0.09, width + 0.11, 0.215, 0.106, trim)
    if shop or door:
        box(0.025, -0.65, top + 0.07, w - 0.05, 0.68, 0.115, metal if shop else trim)
        if shop:
            box(0.04, -0.66, top + 0.028, w - 0.08, 0.04, 0.08, brick)
    if base == concrete:
        box(0.01, -0.16, 0.01, 0.125, 0.19, h - 0.02, trim)
    if balcony:
        box(0.08, -1.02, 0, w - 0.16, 1.04, 0.13, trim)
        for i in range(11):
            box(0.14 + (w - 0.31) * i / 10, -0.965, 0.11, 0.03, 0.03, 1, frame)
        box(0.1, -0.99, 1.08, w - 0.2, 0.075, 0.065, frame)
        for x in [0.11, w - 0.16]:
            box(x, -0.96, 1.07, 0.05, 0.98, 0.06, frame)
    return p


def roof(w, d, kind, m):
    p = Shape()
    if kind == "flat":
        p.box(0, 0, 0, w, d, 0.15, gravel)
        for y in [0, d - 0.12]:
            p.box(0, y, 0.14, w, 0.12, 0.32, trim)
        for x in [0, w - 0.12]:
            p.box(x, 0.119, 0.14, 0.12, d - 0.238, 0.32, trim)
        return p
    rise = min(w, d) * 0.29
    e = 0.24
    a, b, c, f = -e, w + e, -e, d + e
    points = [(a, c, 0), (b, c, 0), (b, f, 0), (a, f, 0)]
    faces = [(3, 2, 1, 0)]
    if kind == "skillion":
        points.extend([(a, c, 0.12), (b, c, 0.12), (b, f, rise), (a, f, rise)])
        faces.extend([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    else:
        inset = 0 if kind == "gabled" else min(w * 0.34, d * 0.45)
        points.extend([(a + inset, d / 2, rise), (b - inset, d / 2, rise)])
        faces.extend([(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
        p.box(a + inset, d / 2 - 0.07, rise - 0.055, b - a - 2 * inset, 0.14, 0.11, m)
    p.solid(points, faces, m)
    return p


def house(w, d, n, kind, base, cover):
    p = Shape()
    p.box(0, 0, 0, w, d, 3 * n, base)
    for side, (x, y, length) in enumerate([(0, 0, w), (w, 0, d), (w, d, w), (0, d, d)]):
        count = round(length / 3)
        step = length / count
        for level in range(n):
            for i in range(count):
                door = not level and not side and i == count // 2
                part = panel("wall_door" if door else "wall_window", step, 3, 0, base, solid=True)
                # The house core replaces the first box of each panel.
                part.points = part.points[8:]
                part.faces = [tuple(i - 8 for i in face) for face in part.faces[6:]]
                part.indices = part.indices[6:]
                p.attach(
                    part, (x + [1, 0, -1, 0][side] * i * step, y + [0, 1, 0, -1][side] * i * step, level * 3), side
                )
    p.attach(roof(w, d, kind, cover), (0, 0, 3 * n), 0)
    return p


def emit(part, kind, w, h, lod=0, depth=None):
    name = f"{style}_{kind}_{round(w * 1000)}_L{lod}"
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(part.points, [], part.faces)
    for slot in part.slots:
        mesh.materials.append(bpy.data.materials[slot])
    for face, index in zip(mesh.polygons, part.indices):
        face.material_index = index
    assert not mesh.validate()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    assert all(v.link_faces for v in bm.verts)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert len({frozenset(tuple(v.co) for v in f.verts) for f in bm.faces}) == len(bm.faces)
    # Every primitive is convex. Check winding per connected component.
    unseen = set(bm.faces)
    while unseen:
        group = set()
        todo = [unseen.pop()]
        while todo:
            face = todo.pop()
            group.add(face)
            for edge in face.edges:
                for other in edge.link_faces:
                    if other in unseen:
                        unseen.remove(other)
                        todo.append(other)
        center = sum((f.calc_center_median() for f in group), Vector()) / len(group)
        assert all((f.calc_center_median() - center).dot(f.normal) > 0 for f in group)
    uv = bm.loops.layers.uv.new()
    for f in bm.faces:
        u = Vector((0, 0, 1)).cross(f.normal)
        if u.length < 0.001:
            u = Vector((1, 0, 0))
        u.normalize()
        v = f.normal.cross(u)
        for loop in f.loops:
            loop[uv].uv = (loop.vert.co.dot(u), loop.vert.co.dot(v))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert mesh.uv_layers.active
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    objects[kind, w, lod] = obj
    tris = sum(len(f.vertices) - 2 for f in mesh.polygons)
    lo, hi = [[func(x[i] for x in part.points) for i in range(3)] for func in (min, max)]
    if depth is None:
        assert max(abs(lo[0]), abs(lo[2]), abs(hi[0] - w), abs(hi[2] - h)) <= 0.001 and tris <= 500
    else:
        assert (
            all(abs(a - b) < 0.001 for a, b in zip(part.points[2], (w, depth, 0)))
            if kind in ("villa", "cottage", "townhouse")
            else abs(lo[2]) < 0.001 and abs(hi[0] + lo[0] - w) < 0.001 and abs(hi[1] + lo[1] - depth) < 0.001
        )
        h = hi[2]
    checks.append(dict(object=name, minBlender=lo, maxBlender=hi, triangles=tris, passed=True))
    modules.append(
        dict(
            style=style,
            type=kind,
            width=w,
            height=h,
            depth=depth,
            lod=lod,
            file=f"{style}/kit.fbx",
            glb=f"{style}/kit.glb",
            object=name,
            materials=part.slots,
            triangles=tris,
        )
    )


def preview():
    scene = bpy.context.scene
    for obj in objects.values():
        obj.hide_render = True

    def place(key, x, y, z, side=0):
        obj = objects[key].copy()
        obj.hide_render = False
        obj.location = (x, y, z)
        obj.rotation_euler.z = side * 1.57079632679
        bpy.context.collection.objects.link(obj)

    if style == "house":
        for i, key in enumerate(["villa", "cottage", "townhouse"]):
            place((key, args.width, 0), (i - 1) * (args.width + 2) - args.width / 2, 0, 0)
        span = max(3 * args.width + 10, args.depth * 2, args.levels * 7 + 10)
        focus = args.levels * 1.5
    else:
        n = dict(residential_tower=9, commercial_office=5, industrial=1).get(style, 4)
        z = 0
        for j in range(n):
            retail = not j and style.startswith("commercial")
            for side, (x, y, count) in enumerate([(-6, 0, 4), (6, 0, 3), (6, 9, 4), (-6, 9, 3)]):
                for i in range(count):
                    kind = "wall_window"
                    if retail:
                        kind = "storefront"
                    elif not j and i == 1 and not side:
                        kind = "wall_door"
                    elif j and i % 2 == 0 and ("balcony", 3, 0) in objects:
                        kind = "balcony"
                    elif side % 2 and i == 0:
                        kind = "wall_plain"
                    place((kind, 3, 0), x + [3, 0, -3, 0][side] * i, y + [0, 3, 0, -3][side] * i, z, side)
            z += 3.6 if retail else height
        place(("roof_gabled" if style == "industrial" else "roof_flat", 12, 0), -6, 0, z)
        span = max(28, z * 1.8)
        focus = z * 0.55
    bpy.ops.mesh.primitive_plane_add(size=1000, location=(0, 0, -0.01))
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 40))
    sun = bpy.context.object
    sun.rotation_euler = (0.55, -0.48, -0.15)
    sun.data.energy = 3
    sun.data.angle = 0.13
    scene.world.color = (0.52, 0.63, 0.82)
    scene.world.use_nodes = False
    bpy.ops.object.camera_add(location=(26, -49, 24 + focus))
    cam = bpy.context.object
    cam.rotation_euler = (Vector((0, 3, focus)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span
    scene.camera = cam
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 5
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 810
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(folder / "preview.png")
    bpy.ops.render.render(write_still=True)


for style, base in styles.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.world = bpy.data.worlds.new("Sky")
    bpy.context.preferences.filepaths.save_version = 0
    folder = out / style
    folder.mkdir(parents=True, exist_ok=True)
    objects = {}
    for name, color in palette.items():
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*(pow(c / 255, 2.2) for c in bytes.fromhex(color)), 1)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Base Color"].default_value = mat.diffuse_color
        mat.roughness = 0.24 if name in (glass, curtain) else 0.76
        shader.inputs["Roughness"].default_value = mat.roughness
    height = 6 if base == siding else 3.6 if base == curtain else 3
    kinds = ["wall_plain", "wall_window", "wall_door", "storefront", "floor_trim", "parapet"]
    if style.startswith("residential") or style == "commercial_mixed":
        kinds.append("balcony")
    for kind in kinds:
        h = dict(storefront=3.6, floor_trim=0.21, parapet=0.6).get(kind, height)
        for w in (1.5, 3, 6):
            for lod in (0, 1):
                if lod and kind == "wall_plain" and base not in (siding, curtain):
                    continue
                emit(panel(kind, w, h, lod, base), kind, w, h, lod)
    cover = sheet if base == siding else clay if base in (brick, plaster) else shingles
    for kind in ("flat", "gabled", "hipped", "skillion"):
        emit(roof(12, 9, kind, cover), "roof_" + kind, 12, None, depth=9)
    if style == "house":
        for name, kind, m, c in [
            ("villa", args.roof, plaster, clay),
            ("cottage", "hipped", brick, shingles),
            ("townhouse", "skillion", concrete, sheet),
        ]:
            emit(house(args.width, args.depth, args.levels, kind, m, c), name, args.width, None, depth=args.depth)
    # Spread out the library for inspection, then export with coincident origins.
    for i, obj in enumerate(objects.values()):
        obj.location = ((i % 6) * max(14, args.width + 3), (i // 6) * max(12, args.depth + 3), 0)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / "kit.blend"))
    for obj in objects.values():
        obj.location = (0, 0, 0)
    bpy.context.view_layer.update()

    def flip(x, y):
        for obj in objects.values():
            obj.data.transform(Matrix.Diagonal((x, y, 1, 1)))
            if x * y < 0:
                obj.data.flip_normals()
            obj.data.update()

    flip(1, -1)
    bpy.ops.export_scene.gltf(filepath=str(folder / "kit.glb"), export_format="GLB", export_yup=True)
    flip(-1, 1)
    bpy.ops.export_scene.fbx(
        filepath=str(folder / "kit.fbx"),
        axis_forward="-Z",
        axis_up="Y",
        apply_scale_options="FBX_SCALE_UNITS",
        bake_space_transform=True,
        bake_anim=False,
    )
    flip(-1, -1)
    if not args.skip_preview:
        preview()

(out / "kit.json").write_text(json.dumps(dict(modules=modules), indent=2))
(out / "validation.json").write_text(
    json.dumps(
        dict(
            blender=bpy.app.version_string,
            tests=[
                "grid",
                "closed components",
                "outward normals",
                "unique faces",
                "used vertices",
                "UV",
                "triangle budget",
            ],
            passed=True,
            modules=checks,
        ),
        indent=2,
    )
)
