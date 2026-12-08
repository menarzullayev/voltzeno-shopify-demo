"""Packaging mock-up render. Run: blender -b -P packaging.py  -> boards/8-packaging.png"""
import math, pathlib, sys

import bpy
from mathutils import Vector

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "models3d"))
# The model script builds everything when run, so only its helpers are loaded here.
source = (HERE.parent / "models3d" / "build_models.py").read_text(encoding="utf-8")
helpers = {"__file__": str(HERE.parent / "models3d" / "build_models.py"), "__name__": "helpers"}
exec(compile(source.rsplit("\nmain()", 1)[0], "build_models", "exec"), helpers)
material, box, volt_cube = helpers["material"], helpers["box"], helpers["volt_cube"]
MM = 0.001
# The chosen mark on its 48 x 48 grid (same path as make_brand.py).
MARK = [(6, 8), (16, 8), (24, 29), (27, 22), (21, 22), (30, 8), (42, 8), (26, 42), (21, 42)]

def mark(centre, size, mat):
    pts = [(centre[0] + (x - 24) * size / 36 * MM, centre[1], centre[2] + (25 - y) * size / 36 * MM) for x, y in MARK]
    mesh = bpy.data.meshes.new("mark")
    mesh.from_pydata(pts, [], [list(range(len(pts)))])
    obj = bpy.data.objects.new("mark", mesh)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)

def label(text, at, size, mat):
    curve = bpy.data.curves.new("t", "FONT")
    curve.body, curve.size, curve.align_x = text, size * MM, "CENTER"
    curve.font = bpy.data.fonts.load("C:/Windows/Fonts/segoeuib.ttf")
    curve.materials.append(mat)
    obj = bpy.data.objects.new("t", curve)
    obj.location = at
    obj.rotation_euler = (math.radians(90), 0, 0)
    bpy.context.collection.objects.link(obj)

def package(x, body, ink, accent, name):
    box((92, 46, 128), (x, 0, 64), body, 3)
    front = -23.2 * MM
    mark((x * MM, front, 82 * MM), 46, accent)
    label("Voltzeno", (x * MM, front, 40 * MM), 15, ink)
    label(name, (x * MM, front, 24 * MM), 8, ink)
    box((92.4, 46.4, 5), (x, 0, 8), accent, 0.5)

def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ink, lime, ice = material("ink", "0b0d12", 0.0, 0.45), material("lime", "c8ff3d", 0.0, 0.4, 0.25), material("ice", "f4f6fa", 0.0, 0.5)
    mats = {"graphite": material("graphite", "2b2f36", 0.15, 0.5), "graphite_metal": material("gm", "4a4f59", 0.85, 0.34),
            "metal": material("metal", "c9ced6", 1.0, 0.28), "black": material("black", "07080a", 0.0, 0.6), "lime": lime}
    package(-62, ink, ice, lime, "Volt Cube 65W")
    package(40, lime, ink, ink, "Stratum 10K")
    before = set(bpy.context.scene.objects)
    volt_cube(mats)
    for obj in set(bpy.context.scene.objects) - before:
        obj.location += Vector((116, -34, 0)) * MM
    floor = material("floor", "151a28", 0.2, 0.25)
    box((900, 600, 2), (0, 60, -1.2), floor)
    scene = bpy.context.scene
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 75
    cam.location = Vector((0.20, -0.74, 0.28))
    cam.rotation_euler = (Vector((0.02, 0, 0.058)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(cam)
    scene.camera = cam
    for loc, energy, colour in (((-0.4, -0.4, 0.5), 5, (1, 1, 1)), ((0.5, -0.1, 0.25), 3, (0.45, 0.6, 1)), ((0.0, 0.35, 0.3), 6, (0.75, 1, 0.3))):
        light = bpy.data.objects.new("a", bpy.data.lights.new("a", "AREA"))
        light.data.energy, light.data.size, light.data.color = energy / 3, 0.3, colour
        light.location = loc
        light.rotation_euler = (Vector((0, 0, 0.06)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(light)
    scene.world = bpy.data.worlds.new("w")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.016, 0.03, 1)
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.view_settings.view_transform = "Standard"
    scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
    scene.render.filepath = str(HERE / "boards" / "8-packaging.png")
    bpy.ops.render.render(write_still=True)

main()
