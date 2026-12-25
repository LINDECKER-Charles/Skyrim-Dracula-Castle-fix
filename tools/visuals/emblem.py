"""The emblem of the patch: the bat of Dracula's Castle, cast in gold, in a cogwheel on a foot.

The bat is the mesh of the installed mod, read by PyNifly (environment variable PYNIFLY: folder of its io_scene_nifly) and
posed here; the rest is modelled here. Only the render is kept: no file of the mod enters the repository.

Run by Blender in background mode, writes emblem.png with a transparent background. BAT is the path, in the folder of the
installed mod, of meshes/halloween/actors/chaurus hunter/bat/mihailbat.nif:
    blender -b --factory-startup --python-exit-code 3 --python tools/visuals/emblem.py -- BAT docs/images [--device cpu|gpu]
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

SIZE, SAMPLES = 900, 96
TARGET, LIFT, SPAN = Vector((0, 0, -0.38)), 8, 3.7  # what the camera looks at, its angle in degrees, the width it sees
LENS, SENSOR = 85, 36
# Place, size, power and colour of the lamps: key, cold edge, warm edge, fill.
LAMPS = [((-4, -5, 4.5), (3, 3), 620, (1.0, 0.86, 0.66)), ((5, 1.5, 2), (1.2, 5), 520, (0.60, 0.80, 1.0)),
         ((-3.5, 4, 3), (1.5, 4), 380, (1.0, 0.92, 0.8)), ((1.5, -6, -1.5), (4, 1), 70, (1.0, 0.8, 0.6))]

WING, BODY = "Bat_-_Vamp009", "Bat_-_Vamp003"  # shapes of the mesh; the other wing is the mirror of this one
SHOULDERS = np.array((0, 22, 110))  # in the mesh, what the wings and the body turn around


# ---------------------------------------------------------------------------------------------------------- materials
def add(tree, kind, inputs=None, **props):
    """A node; `inputs` holds values or sockets to link."""
    node = tree.nodes.new(kind)
    for key, value in props.items():
        setattr(node, key, value)
    for key, value in (inputs or {}).items():
        if isinstance(value, bpy.types.NodeSocket):
            tree.links.new(value, node.inputs[key])
        else:
            node.inputs[key].default_value = value
    return node


def ramp(tree, value, low, high):
    return add(tree, "ShaderNodeMapRange", {"Value": value, "From Min": low, "From Max": high}).outputs[0]


def blend(tree, factor, a, b):
    a, b = ((*c, 1) if isinstance(c, tuple) else c for c in (a, b))
    return add(tree, "ShaderNodeMix", {0: factor, 6: a, 7: b}, data_type="RGBA").outputs[2]


def shader(name):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    return material, material.node_tree, material.node_tree.nodes["Principled BSDF"]


def metal(name, colour, patina, edge, roughness):
    """Worn metal: patina in patches and in the hollows, bare on the edges."""
    material, tree, surface = shader(name)
    where = add(tree, "ShaderNodeTexCoord").outputs["Object"]
    patches = add(tree, "ShaderNodeTexNoise", {"Vector": where, "Scale": 5.5, "Detail": 12.0, "Roughness": 0.78}).outputs[0]
    grain = add(tree, "ShaderNodeTexNoise", {"Vector": where, "Scale": 26.0, "Detail": 6.0, "Roughness": 0.7}).outputs[0]
    hollow = add(tree, "ShaderNodeAmbientOcclusion", {"Distance": 0.22}, samples=8).outputs["AO"]
    rounded = add(tree, "ShaderNodeBevel", {"Radius": 0.035}, samples=6).outputs[0]
    facing = add(tree, "ShaderNodeVectorMath", {0: add(tree, "ShaderNodeNewGeometry").outputs["Normal"], 1: rounded},
                 operation="DOT_PRODUCT").outputs["Value"]

    stained = tuple(c * 0.34 + p * 0.66 for c, p in zip(colour, patina))
    base = blend(tree, ramp(tree, patches, 0.62, 0.36), colour, stained)
    base = blend(tree, ramp(tree, hollow, 0.75, 0.25), base, patina)
    base = blend(tree, ramp(tree, facing, 0.995, 0.90), base, edge)
    tree.links.new(base, surface.inputs["Base Color"])
    rough = add(tree, "ShaderNodeMapRange", {"Value": grain, "From Min": 0.3, "From Max": 0.7,
                                             "To Min": roughness, "To Max": roughness + 0.26}).outputs[0]
    tree.links.new(rough, surface.inputs["Roughness"])
    bump = add(tree, "ShaderNodeBump", {"Height": grain, "Strength": 0.16, "Distance": 0.03}).outputs[0]
    tree.links.new(bump, surface.inputs["Normal"])
    surface.inputs["Metallic"].default_value = 1.0
    return material


def materials():
    return {"brass": metal("brass", (0.83, 0.52, 0.17), (0.16, 0.085, 0.03), (1.0, 0.80, 0.42), 0.24),
            "steel": metal("steel", (0.40, 0.41, 0.43), (0.10, 0.095, 0.09), (0.86, 0.87, 0.90), 0.30),
            "gold": metal("gold", (1.0, 0.72, 0.30), (0.62, 0.36, 0.12), (1.0, 0.90, 0.60), 0.24)}


# ----------------------------------------------------------------------------------------------------------- geometry
def turn(x=0, y=0, z=0):
    return Euler([math.radians(v) for v in (x, y, z)]).to_matrix().to_4x4()


def move(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def solid(verts, faces, material, place, bevel=0.0):
    mesh = bpy.data.meshes.new("part")
    mesh.from_pydata(verts, [], faces)
    work = bmesh.new()
    work.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(work, faces=work.faces)
    work.to_mesh(mesh)
    work.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.materials.append(material)
    part = bpy.data.objects.new("part", mesh)
    part.matrix_world = place
    bpy.context.scene.collection.objects.link(part)
    if bevel:
        edges = part.modifiers.new("bevel", "BEVEL")
        edges.width, edges.segments, edges.limit_method, edges.angle_limit = bevel, 3, "ANGLE", math.radians(32)
    else:
        part.modifiers.new("weld", "WELD").merge_threshold = 1e-4  # a mesh of the game is split along its texture seams
    part.modifiers.new("normals", "WEIGHTED_NORMAL").keep_sharp = True


def lathe(profile, material, place, ring=False, turns=128, bevel=0.012):
    """`profile`: (radius, height) points turned around Z, joined end to end for a ring, capped otherwise."""
    count = len(profile)
    angles = [math.tau * i / turns for i in range(turns)]
    verts = [(r * math.cos(a), r * math.sin(a), z) for a in angles for r, z in profile]
    faces = [(i * count + j, (i + 1) % turns * count + j, (i + 1) % turns * count + (j + 1) % count, i * count + (j + 1) % count)
             for i in range(turns) for j in range(count if ring else count - 1)]
    if not ring:
        faces += [tuple(i * count + end for i in range(turns)) for end in (0, count - 1)]
    solid(verts, faces, material, place, bevel)


def cog(teeth, outer, root, hole, thick, material):
    """A toothed ring that faces the camera."""
    profile = [(-0.27, root), (-0.17, outer), (0.17, outer), (0.27, root), (0.5, root)]  # one tooth: share of a turn, radius
    points = [(math.tau * (i + share) / teeth, radius) for i in range(teeth) for share, radius in profile]
    n = len(points)
    bore = [(angle, hole) for angle, _ in points]
    verts = [(r * math.sin(a), y, r * math.cos(a)) for ring in (points, bore) for y in (-thick / 2, thick / 2) for a, r in ring]
    faces = [(a * n + i, a * n + (i + 1) % n, b * n + (i + 1) % n, b * n + i) for i in range(n) for a, b in ((0, 1), (2, 3), (0, 2), (1, 3))]
    solid(verts, faces, material, Matrix(), 0.012)


def bat(mesh, material, place, width, body, wings, girth):
    """The bat, `width` wide, its face to the camera: body and wings are pitched apart, in degrees, the body enlarged by `girth`."""
    sys.path.insert(0, str(Path(os.environ["PYNIFLY"]) / "io_scene_nifly"))
    from pyn.pynifly import NifFile
    shapes = {shape.name: shape for shape in NifFile(str(mesh)).shapes}
    wing, trunk = (np.array(shapes[name].verts, float) for name in (WING, BODY))
    trunk[:, 0] -= (trunk[:, 0].min() + trunk[:, 0].max()) / 2

    def pitched(verts, angle):
        return (verts - SHOULDERS) @ np.array((turn(x=angle) @ turn(z=180)).to_3x3()).T

    right = pitched(wing, wings)
    parts = [(right, WING), (right * (-1, 1, 1), WING), (pitched(trunk, body) * girth, BODY)]
    every = np.concatenate([verts for verts, _ in parts])
    low, high = every.min(0), every.max(0)
    for verts, name in parts:
        verts = (verts - (low + high) / 2) * width / (high - low)[0]
        solid(verts.tolist(), [tuple(face) for face in shapes[name].tris], material, place)


def emblem(kit, mesh):
    cog(14, 1.20, 1.02, 0.80, 0.24, kit["steel"])
    lathe([(0.77, -0.14), (0.83, -0.14), (0.83, 0.14), (0.77, 0.14)], kit["brass"], turn(x=90), ring=True, turns=192, bevel=0.014)
    bat(mesh, kit["gold"], move(0, -0.45, 0.04), 2.75, body=-40, wings=110, girth=1.12)
    lathe([(0.589, -1.936), (0.589, -1.851), (0.513, -1.794), (0.285, -1.727), (0.143, -1.623), (0.095, -1.518), (0.19, -1.442),
           (0.19, -1.376), (0.095, -1.309), (0.114, -1.214), (0.19, -1.157), (0.19, -1.10)], kit["brass"], Matrix())


# ------------------------------------------------------------------------------------------------------------- studio
def aim(thing, at, target):
    thing.location = at
    thing.rotation_euler = (target - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(thing)


def studio():
    scene = bpy.context.scene
    lift = math.radians(LIFT)
    scene.camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    scene.camera.data.lens, scene.camera.data.sensor_width = LENS, SENSOR
    aim(scene.camera, TARGET + Vector((0, -math.cos(lift), math.sin(lift))) * SPAN * LENS / SENSOR, TARGET)
    for at, size, power, colour in LAMPS:
        lamp = bpy.data.lights.new("lamp", "AREA")
        lamp.shape, lamp.size, lamp.size_y, lamp.energy, lamp.color = "RECTANGLE", *size, power, colour
        aim(bpy.data.objects.new("lamp", lamp), at, TARGET)
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    up = add(tree, "ShaderNodeSeparateXYZ", {"Vector": add(tree, "ShaderNodeTexCoord").outputs["Generated"]}).outputs[2]
    sky = blend(tree, ramp(tree, up, -0.25, 0.55), (0.030, 0.020, 0.012), (0.42, 0.46, 0.52))
    tree.links.new(sky, tree.nodes["Background"].inputs["Color"])
    tree.nodes["Background"].inputs["Strength"].default_value = 0.7


def settings(device):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if device == "gpu":
        cycles = bpy.context.preferences.addons["cycles"].preferences
        cycles.compute_device_type = "OPTIX"
        cycles.get_devices()
        for found in cycles.devices:
            found.use = found.type == "OPTIX"
    scene.cycles.device = device.upper()
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = SAMPLES, True, 6
    scene.render.film_transparent = True
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
    scene.view_settings.look, scene.view_settings.exposure = "AgX - Medium High Contrast", 0.35


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("bat", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--device", choices=("cpu", "gpu"), default="cpu")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    settings(args.device)
    studio()
    emblem(materials(), args.bat)
    bpy.context.scene.render.filepath = str((args.out / "emblem.png").resolve())
    bpy.ops.render.render(write_still=True)
    print("rendered emblem", flush=True)


main()
