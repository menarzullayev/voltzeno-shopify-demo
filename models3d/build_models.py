"""Six Voltzeno products as 3D models, built from code after the product photos (real-world metres).

Run: blender -b -P build_models.py -- [--preview] [--only handle]
Writes <handle>.glb next to this file, and posters/<handle>.png with --preview.
Millimetres, Z up, front faces -Y.
"""
import math, pathlib, sys, time

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = pathlib.Path(__file__).parent
MM = 0.001

def material(name, hex_colour, metallic=0.0, roughness=0.5, glow=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    # sRGB hex to the linear values Blender expects.
    lin = [((c / 255 + 0.055) / 1.055) ** 2.4 if c / 255 > 0.04045 else c / 255 / 12.92 for c in bytes.fromhex(hex_colour)]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = roughness
    if glow:
        b.inputs["Emission Color"].default_value = (*lin, 1)
        b.inputs["Emission Strength"].default_value = glow
    return m

def materials():
    return {"graphite": material("graphite", "2e323a", 0.15, 0.46), "graphite_metal": material("graphite_metal", "5b606a", 0.9, 0.3),
            "metal": material("metal", "cfd3d9", 1.0, 0.24), "black": material("black", "0a0b0e", 0.0, 0.55),
            "lime": material("lime", "c8ff1e", 0.0, 0.38, glow=0.25)}

def extra(name):
    """Materials only some products need."""
    spec = {"alu": ("787d87", 0.85, 0.55), "shell": ("4a4e57", 0.7, 0.45), "gunmetal": ("858a94", 0.95, 0.3), "gold": ("c9a14a", 1.0, 0.3), "white": ("e9ebee", 0.1, 0.12),
            "pad": ("2c3038", 0.05, 0.72), "led": ("57e05a", 0.0, 0.3, 0.6), "soft": ("2b2e35", 0.05, 0.6)}[name]
    return bpy.data.materials.get(name) or material(name, *spec)

def finish(obj, mat, bevel=0.0):
    obj.data.materials.append(mat)
    if bevel:
        mod = obj.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments, mod.limit_method = bevel, 8 if bevel > 0.004 else 4, "ANGLE"
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    shade(obj)
    return obj

def shade(obj):
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.set_sharp_from_angle(angle=math.radians(40))

def mesh_object(name, verts, faces):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([Vector(v) * MM for v in verts], [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    return o

def rounded(w, h, r, n=10):
    """Outline of a rounded rectangle, counter-clockwise."""
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    pts = []
    for cx, cy, start in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(start + 90 * i / n)), cy + r * math.sin(math.radians(start + 90 * i / n))) for i in range(n + 1)]
    return pts

# Where the 2D outline lies and which way it is extruded.
PLANES = {"xy": lambda a, b, d: (a, b, d), "xz": lambda a, b, d: (a, d, b), "yz": lambda a, b, d: (d, a, b)}

def prism(outline, depth, at, mat, plane="xy", bevel=0.0, inner=None):
    """Extrude an outline; with an inner outline of the same point count it becomes a frame."""
    n, put = len(outline), PLANES[plane]
    loops = [outline] + ([inner] if inner else [])
    verts = [Vector(put(a, b, d)) + Vector(at) for loop in loops for d in (-depth / 2, depth / 2) for a, b in loop]
    faces = []
    for k in range(len(loops)):
        base = k * 2 * n
        faces += [(base + i, base + (i + 1) % n, base + n + (i + 1) % n, base + n + i) for i in range(n)]
    if inner:
        for side in (0, n):
            faces += [(side + i, side + (i + 1) % n, 2 * n + side + (i + 1) % n, 2 * n + side + i) for i in range(n)]
    else:
        faces += [tuple(range(n)), tuple(range(n, 2 * n))]
    o = mesh_object("prism", verts, faces)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent()
    bpy.ops.object.mode_set(mode="OBJECT")
    return finish(o, mat, bevel * MM)

def cut(target, cutter):
    mod = target.modifiers.new("cut", "BOOLEAN")
    mod.operation, mod.object, mod.solver, mod.material_mode = "DIFFERENCE", cutter, "EXACT", "TRANSFER"
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter)
    shade(target)

def box(size, at, mat, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=[v * MM for v in at], rotation=rot)
    o = bpy.context.object
    o.scale = [v * MM / 2 for v in size]
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel * MM)

def disc(radius, depth, at, mat, bevel=0.0, rot=(0, 0, 0), scale=(1, 1, 1), top=None):
    if top is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=radius * MM, depth=depth * MM, location=[v * MM for v in at], rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=72, radius1=radius * MM, radius2=top * MM, depth=depth * MM,
                                        location=[v * MM for v in at], rotation=rot)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel * MM)

def ring(radius, thickness, at, mat, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius * MM, minor_radius=thickness * MM, major_segments=96, minor_segments=12,
                                     location=[v * MM for v in at], rotation=rot)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat)

def sphere(radius, at, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=radius * MM, location=[v * MM for v in at])
    return finish(bpy.context.object, mat)

def spline(points, steps):
    """Catmull-Rom curve through the points."""
    p = [Vector(points[0])] + [Vector(v) for v in points] + [Vector(points[-1])]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for s in range(steps):
            t = s / steps
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]

def tube(points, radius, mat, steps=10, sides=20, repeat=0):
    """A round cable or arm; with repeat it gets UVs, so a texture runs along it that many times around."""
    path = spline(points, steps)
    tangents = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
    side = tangents[0].orthogonal().normalized()
    verts, lengths = [], [0.0]
    for i, (at, t) in enumerate(zip(path, tangents)):
        side = (side - t * side.dot(t)).normalized()
        up = t.cross(side)
        verts += [at + (side * math.cos(a) + up * math.sin(a)) * radius for a in (2 * math.pi * k / sides for k in range(sides))]
        if i:
            lengths.append(lengths[-1] + (at - path[i - 1]).length)
    faces, uvs = [], []
    tile = 2 * math.pi * radius / repeat if repeat else 1
    for i in range(len(path) - 1):
        for k in range(sides):
            faces.append((i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k))
            u0, u1 = k / sides * repeat, (k + 1) / sides * repeat
            v0, v1 = lengths[i] / tile, lengths[i + 1] / tile
            uvs += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    faces += [tuple(range(sides))[::-1], tuple(range((len(path) - 1) * sides, len(path) * sides))]
    o = mesh_object("tube", verts, faces)
    if repeat:
        layer = o.data.uv_layers.new(name="UVMap")
        for i, uv in enumerate(uvs):
            layer.data[i].uv = uv
    return finish(o, mat)

def braid():
    """Woven sleeve: a colour tile and a matching normal map, both generated here."""
    if "braid" in bpy.data.materials:
        return bpy.data.materials["braid"]
    n = 64
    y, x = np.mgrid[0:n, 0:n] / n
    a, b = (x + y) * 2 % 1, (x - y) * 2 % 1
    over = (np.floor((x + y) * 2) + np.floor((x - y) * 2)) % 2
    height = np.where(over == 0, np.sin(np.pi * a) * (0.6 + 0.4 * np.sin(np.pi * b)), np.sin(np.pi * b) * (0.6 + 0.4 * np.sin(np.pi * a)))
    grey = 0.07 + 0.27 * height
    colour = np.dstack([grey, grey * 1.04, grey * 1.14, np.ones_like(grey)])
    dx, dy = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * 4, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 4
    normal = np.dstack([-dx, -dy, np.ones_like(dx)])
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    normal = np.dstack([normal * 0.5 + 0.5, np.ones_like(dx)])
    m = material("braid", "444850", 0.15, 0.62)
    tree = m.node_tree
    shader = tree.nodes["Principled BSDF"]
    for name, pixels, data in (("braid_colour", colour, False), ("braid_normal", normal, True)):
        image = bpy.data.images.new(name, n, n, alpha=True)
        if data:
            image.colorspace_settings.name = "Non-Color"
        image.pixels = pixels.astype(np.float32).ravel()
        image.pack()
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        if data:
            bump = tree.nodes.new("ShaderNodeNormalMap")
            tree.links.new(node.outputs["Color"], bump.inputs["Color"])
            tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        else:
            tree.links.new(node.outputs["Color"], shader.inputs["Base Color"])
    return m

def port(bodies, kind, x, z, face, m, tongue=None):
    """A real recess in the front face (y = face) with its lip, tongue and contacts."""
    w, h, r = {"c": (9.4, 3.6, 1.8), "a": (13.2, 6.0, 0.7), "hdmi": (15, 5.6, 1.2), "sd": (25, 2.6, 0.9), "micro": (12.5, 1.7, 0.6)}[kind]
    def outline(grow):
        if kind != "hdmi":
            return rounded(w + grow, h + grow, max(r + grow / 2, 0.3))
        half, top = (w + grow) / 2, (h + grow) / 2
        return [(half, top), (-half, top), (-half, -0.6), (-half + 2.2, -top), (half - 2.2, -top), (half, -0.6)]
    for body in bodies if isinstance(bodies, list) else [bodies]:
        cut(body, prism(outline(0), 14, (x, face, z), m["black"], "xz"))
    prism(outline(0), 0.6, (x, face + 6.6, z), m["black"], "xz")
    if kind in ("c", "a", "hdmi"):
        lip = extra("gold") if kind == "hdmi" else m["black"]
        prism(outline(0), 0.7, (x, face + 0.45, z), lip, "xz", inner=outline(-0.5))
    prism(outline(1.7), 0.35, (x, face - 0.06, z), m["black"], "xz", inner=outline(0))
    colour = tongue or m["black"]
    if kind == "c":
        prism(rounded(6.4, 0.9, 0.4), 4.5, (x, face + 3.2, z), colour, "xz")
    if kind == "a":
        box((10.8, 5, 2), (x, face + 3.2, z + 1.1), tongue or m["lime"], 0.25)
        for k in (-3.4, 3.4):
            box((1.5, 3.5, 0.5), (x + k, face + 2.6, z - 2), extra("gold"))
    if kind == "hdmi":
        box((11, 4.5, 1.3), (x, face + 3, z + 0.4), m["black"], 0.2)
        for k in range(-4, 5, 2):
            box((0.8, 2.4, 0.3), (x + k, face + 1.9, z - 0.4), extra("gold"))

def plug(base, direction, m, body_radius=6.2):
    """USB-C plug: lime strain relief, anodised shell, steel tip. Starts where the cable ends."""
    d = Vector(direction).normalized()
    turn = d.to_track_quat("Y", "Z").to_euler()
    along = lambda k: Vector(base) + d * k

    def piece(outline, length, k, mat, bevel=0.0, inner=None):
        o = prism(outline, length, (0, 0, 0), mat, "xz", bevel, inner)
        o.rotation_euler, o.location = turn, along(k) * MM
        return o
    r = body_radius
    k = r / 6.2
    disc(r * 0.78, 9, along(4), m["lime"], 0.8, d.to_track_quat("Z", "Y").to_euler(), top=r * 0.98)
    piece(rounded(r * 2.2, r * 1.55, r * 0.72), 18, 17, extra("shell"), 1.1)
    piece(rounded(8.4 * k, 2.7 * k, 1.35 * k), 8.5 * k, 26 + 4.2 * k, m["metal"], 0.3, rounded(7.2 * k, 1.6 * k, 0.8 * k))
    piece(rounded(7.4 * k, 1.8 * k, 0.9 * k), 1.0, 26.6, m["black"])
    piece(rounded(5.6 * k, 0.6 * k, 0.3 * k), 5 * k, 26 + 3.5 * k, m["black"])

# ---- products ----
def volt_cube(m):
    # packaging.py reuses this with the five base materials only.
    body = box((50, 50, 50), (0, 0, 25), m["graphite"], 10)
    port(body, "c", -13.5, 19, -25, m, m["lime"])
    port(body, "c", -1, 19, -25, m, m["lime"])
    port(body, "a", 13.5, 19, -25, m)
    box((38, 0.8, 1.3), (0, -24.9, 10.5), m["lime"], 0.35)
    for x in (-8, 8):
        box((9.5, 4.5, 1.2), (x, 0, 49.8), m["black"], 0.5)
        blade = prism(rounded(7, 22, 2.4), 1.5, (x, 0, 58), m["metal"], "xz", 0.35)
        cut(blade, disc(1.7, 8, (x, 0, 63), m["black"], rot=(math.radians(90), 0, 0)))

def flux_pad(m):
    prism(rounded(112, 70, 33, 20), 17, (0, 0, 8.5), m["graphite"], bevel=5)
    prism(rounded(112.5, 70.5, 33.2, 20), 1.4, (0, 0, 3.6), m["lime"], inner=rounded(108, 66, 31, 20))
    # Earbud spot: a thin lime outline of a rounded square.
    prism(rounded(40, 38, 12), 0.5, (25, -4, 17), m["lime"], inner=rounded(39, 37, 11.5))
    ring(7.6, 1.1, (-25, 6, 17.2), m["lime"])
    tube([(-25, 6, 15), (-20, 7, 38), (-14, 8, 58), (-6, 8, 68), (6, 8, 71), (22, 6, 71), (34, 4, 71)], 5.2, extra("gunmetal"), 12, 28)
    # Phone disc, turned a little to the left and leaning back.
    centre = Vector((-29, -5, 82))
    normal = Vector((-0.52, -0.84, 0.18)).normalized()
    turn = normal.to_track_quat("Z", "Y").to_euler()
    disc(30, 10, centre, extra("gunmetal"), 2.2, turn)
    disc(27.6, 1, centre + normal * 5.0, extra("pad"), 0.3, turn)
    ring(28.3, 0.65, centre + normal * 5.3, m["lime"], turn)
    tube([centre - normal * 4, (-17, 7, 74), (-10, 8, 67)], 4, extra("gunmetal"), 8)
    # Watch puck: dark body, glossy white top, lime base line.
    disc(16.5, 9, (40, 3, 73), m["black"], 1.6)
    disc(16.9, 1.3, (40, 3, 69), m["lime"], 0.4)
    ring(14.6, 0.8, (40, 3, 77.5), m["metal"])
    disc(14, 1.6, (40, 3, 77.4), extra("white"), 0.7)
    disc(7, 0.3, (40, 3, 78.2), extra("white"))

def stratum_10k(m):
    body = prism(rounded(68, 138, 15), 19, (0, 0, 9.5), m["graphite"], bevel=5.5)
    seam = prism(rounded(69.5, 139.5, 15.2), 0.9, (0, 0, 9.5), m["lime"], inner=rounded(65, 135, 13.5))
    # The port end is cut flat and closed with its own plate.
    for part in (body, seam):
        cut(part, box((90, 14, 30), (0, -72, 9.5), m["graphite"]))
    plate = prism(rounded(57, 16.4, 8), 1.8, (0, -65.6, 9.5), extra("soft"), "xz", 0.6)
    port([body, plate], "c", -11, 9.5, -66.5, m, m["metal"])
    port([body, plate], "a", 11, 9.5, -66.5, m, m["lime"])
    for i in range(4):
        disc(1.15, 0.4, (-10.5 + i * 7, -47, 19), m["lime"])

def port_eight(m):
    alu = extra("alu")
    body = prism(rounded(130, 31, 5), 17, (0, 0, 8.5), alu, bevel=2.2)
    face = -15.5
    port(body, "sd", -27, 10.6, face, m)
    port(body, "micro", -26, 5.4, face, m)
    port(body, "c", -5.5, 8.5, face, m, m["metal"])
    port(body, "a", 10.5, 8.5, face, m, m["lime"])
    port(body, "a", 27.5, 8.5, face, m, m["lime"])
    port(body, "hdmi", 47, 8.5, face, m)
    # Network socket on the left end, framed in lime.
    cut(body, box((18, 15, 12), (-65, 0, 8.5), m["black"]))
    box((0.6, 15, 12), (-56.2, 0, 8.5), m["black"])
    prism(rounded(15.8, 12.8, 1.2), 0.7, (-64.9, 0, 8.5), m["metal"], "yz", inner=rounded(14.4, 11.4, 0.8))
    for k in range(-4, 5):
        box((4, 0.55, 2.6), (-59.5, k * 1.15, 4.8), extra("gold"))
    box((5, 7, 3), (-61, 0, 12.4), m["black"])
    for y in (-5.2, 5.2):
        box((0.8, 3, 2), (-64.8, y, 13.1), extra("led"), 0.3)
    prism(rounded(27.5, 15.6, 4.5), 0.9, (-64.7, 0, 8.5), m["lime"], "yz", inner=rounded(25.9, 14, 3.8))
    box((11, 1.8, 0.5), (53, -7, 17), m["lime"], 0.2)
    disc(4.2, 9, (69, 6, 8.5), m["black"], 1, (0, math.radians(90), 0), top=3.2)
    tube([(72, 6, 8.5), (84, 8, 8.5), (91, 22, 7), (80, 38, 6), (55, 42, 5), (20, 42, 5), (-4, 42, 5)], 2.9, braid(), 14, 16, 5)
    plug((-3, 42, 5), (-1, 0, 0), m, 4.8)

def grip_mount(m):
    face, z = (math.radians(90), 0, 0), 34
    disc(30, 12, (0, 0, z), m["graphite"], 3, face)
    disc(27.4, 1.4, (0, -5.8, z), extra("pad"), 0.5, face)
    ring(28.4, 1.0, (0, -5.9, z), m["lime"], face)
    disc(14, 9, (0, 9.5, z), m["graphite"], 1.5, face, top=10)
    sphere(11, (0, 19, z), extra("soft"))
    disc(7, 10, (0, 29, z), m["black"], 1, face)
    disc(14.5, 5, (0, 34, z), m["graphite"], 1.6, face)
    # Knurled lock ring.
    disc(16.2, 11, (0, 41.5, z), extra("soft"), 0.8, face)
    for i in range(30):
        a = 2 * math.pi * i / 30
        box((1.8, 9.6, 1.6), (16.5 * math.cos(a), 41.5, z + 16.5 * math.sin(a)), extra("soft"), 0.45, (0, -a + math.pi / 2, 0))
    disc(15.5, 3, (0, 48, z), m["graphite"], 0.8, face)
    outline = [(-8, -31), (8, -31), (12.5, -20), (15.5, 0), (12.5, 20), (8, 31), (-8, 31), (-12.5, 20), (-15.5, 0), (-12.5, -20)]
    prism([(x, b + z) for x, b in outline], 9, (0, 53.5, 0), m["graphite"], "xz", 3)
    for side in (1, -1):
        jaw = [(57, 6.5), (84, 6), (86, 8), (85, 10.5), (70, 11.5), (66, 14), (57, 14)]
        prism([(y, z + side * b) for y, b in jaw], 17, (0, 0, 0), m["graphite"], "yz", 1.4)
        box((17.4, 21, 2.6), (0, 74, z + side * 5.4), m["lime"], 1.1)

def loop_cable(m):
    sleeve, radius = braid(), 5.4
    sweep, steps = 980, 82
    points = [(-45, -80, 5.6), (-52, -62, 5.6)]
    for i in range(steps + 1):
        t = i / steps
        a = math.radians(224 - sweep * t)
        # Each turn sits a little further in, so the three strands stay visible.
        r = 68 - 23 * t + 0.6 * math.sin(t * 23)
        points.append((r * math.cos(a) * 1.05, r * math.sin(a) * 0.95, 5.6 + 12 * math.sin(math.pi * t)))
    points += [(46, -58, 7), (45, -78, 5.6)]
    tube(points, radius, sleeve, 8, 20, 6)
    plug((-45, -79, 5.6), (0.24, -1, 0), m, 8.2)
    plug((45, -77, 5.6), (-0.24, -1, 0), m, 8.2)

MODELS = {"volt-cube-65w": volt_cube, "flux-pad-3-in-1": flux_pad, "stratum-10k": stratum_10k,
          "port-eight-hub": port_eight, "grip-mag-mount": grip_mount, "loop-240w-cable": loop_cable}
# Camera directions that match each product's main photo.
VIEWS = {"volt-cube-65w": (0.38, -1, 0.34), "flux-pad-3-in-1": (0.04, -1, 0.46), "stratum-10k": (-0.55, -0.8, 0.72),
         "port-eight-hub": (-0.5, -0.85, 0.58), "grip-mag-mount": (0.68, -0.74, 0.2), "loop-240w-cable": (0.0, -0.8, 0.62)}

def preview(handle):
    scene = bpy.context.scene
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ v.co for o in scene.objects if o.type == "MESH" for v in o.data.vertices]
    centre = Vector([(min(c[i] for c in corners) + max(c[i] for c in corners)) / 2 for i in range(3)])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 90
    forward = -Vector(VIEWS[handle]).normalized()
    turn = forward.to_track_quat("-Z", "Y")
    cam.rotation_euler = turn.to_euler()
    # Step back until every vertex is inside the frame.
    inverse = turn.to_matrix().inverted()
    half = cam.data.sensor_width / 2 / cam.data.lens * 0.9
    local = [inverse @ (c - centre) for c in corners]
    distance = max(p.z + max(abs(p.x), abs(p.y)) / half for p in local)
    cam.location = centre - forward * distance
    scene.collection.objects.link(cam)
    scene.camera = cam
    for loc, power in (((-1, -1.2, 1.6), 2.6), ((2, -0.4, 0.8), 1.2), ((0.3, 2, 1.4), 2.4), ((-2, 0.2, 0.2), 0.8)):
        light = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        light.data.energy, light.data.angle = power, math.radians(25)
        light.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(light)
    world = scene.world or bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.54, 0.62, 1)
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.use_raytracing = True
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x = scene.render.resolution_y = 1200
    scene.render.film_transparent = True
    (HERE / "posters").mkdir(exist_ok=True)
    scene.render.filepath = str(HERE / "posters" / f"{handle}.png")
    bpy.ops.render.render(write_still=True)

def main():
    start = time.monotonic()
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else list(MODELS)
    for n, handle in enumerate(only, 1):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        MODELS[handle](materials())
        target = HERE / f"{handle}.glb"
        bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB", export_apply=True, export_yup=True)
        triangles = sum(len(p.vertices) - 2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
        size = target.stat().st_size
        assert size < 3_000_000, f"{handle} is too heavy for the web: {size}"
        if "--preview" in sys.argv:
            preview(handle)
        spent = time.monotonic() - start
        print(f"Progress: {n}/{len(only)} {handle} {size // 1024} KB, {triangles} triangles; elapsed {spent:.0f}s, ETA {spent / n * (len(only) - n):.0f}s", flush=True)

main()
