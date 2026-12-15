import math
import os
import sys
import time
from math import floor, radians
from pathlib import Path

import bpy
from mathutils import Euler, Vector

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from sequence import colors, cuts, dark, index, pose, sm

MODELS_DIR = root.parent / "Models"
EDITIONS = [
    ("Sienna", "Loop-Sienna.blend", "Phone Loop   /   Sienna"),
    ("Iolite", "Loop-Iolite.blend", "Phone Loop   /   Iolite"),
    ("Sulfur", "Loop-Sulfur.blend", "01   |   Phone Loop   •   Sulfur"),
]


def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 32
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.032
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPTIX"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.use_persistent_data = True

    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.render.image_settings.compression = 15
    scene.render.dither_intensity = 1.5

    scene.view_settings.view_transform = "Khronos PBR Neutral"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.001

    assets_col = bpy.data.collections.new("ASSETS_HIDDEN")
    scene.collection.children.link(assets_col)

    source_cols = {}
    for name, fname, col_name in EDITIONS:
        blend_path = os.path.join(MODELS_DIR, fname)
        with bpy.data.libraries.load(blend_path, link=False) as (_data_from, data_to):
            data_to.collections = [col_name]
        c = data_to.collections[0]
        c.name = f"SRC_{name}"
        assets_col.children.link(c)
        source_cols[name] = c

    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == assets_col:
            lc.exclude = True

    rigs = {}
    for name in ("Sienna", "Iolite", "Sulfur"):
        for slot in ("A", "B"):
            emp = bpy.data.objects.new(f"RIG_{name}_{slot}", None)
            emp.instance_type = "COLLECTION"
            emp.instance_collection = source_cols[name]
            emp.empty_display_size = 20.0
            scene.collection.objects.link(emp)
            emp.hide_render = True
            emp.hide_viewport = True
            rigs[f"{name}_{slot}"] = emp

    cam_data = bpy.data.cameras.new("PromoCam")
    cam_data.lens = 55.0
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 1.0
    cam_data.clip_end = 10000.0
    cam_data.dof.use_dof = False
    cam_obj = bpy.data.objects.new("PromoCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    origin_emp = bpy.data.objects.new("LightOrigin", None)
    scene.collection.objects.link(origin_emp)

    def add_area(name, loc, size_x, size_y, energy, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = size_x
        ld.size_y = size_y
        ld.energy = energy
        ld.color = color
        ld.spread = math.radians(110)
        lo = bpy.data.objects.new(name, ld)
        lo.location = loc
        scene.collection.objects.link(lo)
        c = lo.constraints.new("TRACK_TO")
        c.target = origin_emp
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
        return lo

    lights = {
        "key": add_area(
            "KeyLight", (320, 260, 480), 380, 460, 1250000, (1.0, 0.985, 0.965)
        ),
        "fill": add_area(
            "FillLight", (-380, -160, 300), 460, 500, 480000, (0.95, 0.97, 1.0)
        ),
        "rim1": add_area("RimTop", (0, 420, -200), 520, 160, 980000, (1.0, 1.0, 1.0)),
        "rim2": add_area(
            "RimSide", (-400, 120, -160), 200, 520, 680000, (0.97, 0.98, 1.0)
        ),
    }

    lights["blade"] = add_area("Strip", (0, 0, 300), 41, 490, 155000)
    world = bpy.data.worlds.new("Cove")
    scene.world = world
    world.use_nodes = True
    scene.render.film_transparent = True
    scene.cycles.adaptive_min_samples = 4
    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.34
    scene.cycles.use_animated_seed = False
    print("DEVICE", [(d.name, d.type) for d in prefs.devices if d.use], flush=True)
    assert any(d.use for d in prefs.devices)
    return scene, rigs, cam_obj, lights, world.node_tree.nodes["Background"]


scene, rigs, cam, lights, env = build_scene()
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
if not args:
    args = ["0", str(cuts[-1])]
(root / "frames").mkdir(exist_ok=True)
(root / "checks").mkdir(exist_ok=True)
test = args[0] == "test"
if test:
    scene.render.resolution_percentage = 30
    scene.cycles.samples = 5
    frames = map(int, args[1:])
else:
    frames = range(int(args[0]), int(args[1]))
for f in frames:
    dest = root / ("checks" if test else "frames") / (f"{f:04d}.png")
    if not test and dest.exists():
        continue
    i = index(f)
    a, b = cuts[i : i + 2]
    t = (f - a) / (b - a - 1)
    w, state, _ = pose(f, i)
    d = i in dark
    c = colors[i]
    edge = [(1, 0.42, 0.20), (0.35, 1, 0.91), (0.84, 1, 0.24)][c]
    env.inputs[0].default_value = (
        *[(1, 0.86, 0.78), (0.88, 0.80, 1), (0.96, 1, 0.81)][c],
        1,
    )
    env.inputs[1].default_value = 0.023 if d else 0.37
    L = lights["key"]
    L.location = (-235, 315, 140 if d else 410)
    L.data.size = 420
    L.data.size_y = 112 if d else 350
    L.data.energy = 510000 if d else 1160000
    L = lights["fill"]
    L.location = (330, -260, 240)
    L.data.energy = 68000 if d else 370000
    L = lights["rim1"]
    L.location = (40, 300, -115)
    L.data.energy = 1060000 if d else 830000
    L.data.color = edge if d else (1, 1, 1)
    L = lights["rim2"]
    L.location = (-380, -90, -100)
    L.data.energy = 1150000 if d else 670000
    L.data.size = 92
    L = lights["blade"]
    L.location = (-380 + 780 * sm(t), -110, 255)
    L.data.energy = 132000 if d else 94000
    L.data.color = edge if i in (2, 7, 8, 9, 17) else (0.90, 0.95, 1)
    if i in (4, 5, 6, 7, 8, 9):
        L.location.x = 150
    if i in (0, 2, 17):
        for tag, fac in zip(
            ["key", "fill", "rim1", "rim2", "blade"], [0.30, 0.38, 0.44, 0.56, 0.59]
        ):
            lights[tag].data.energy *= fac
    cam.data.lens = 83 if w > 185 else 64
    cam.location = (0, 0, w * cam.data.lens / 36)
    cam.data.dof.use_dof = i in (0, 1, 2, 7, 8, 9, 17)
    cam.data.dof.focus_distance = cam.location.z
    cam.data.dof.aperture_fstop = 8 if w < 55 else 5
    for r in rigs.values():
        if r.animation_data:
            r.animation_data_clear()
        r.hide_render = r.hide_viewport = True

    for dt in (-0.35, 0, 0.35):
        width, _, parts = pose(max(a, min(b - 1, f + dt)), i)
        for key, angles, focus, offset in parts:
            r = rigs[key]
            r.hide_render = r.hide_viewport = False
            r.rotation_euler = Euler([radians(x) for x in angles])
            r.location = (
                Vector(offset)
                - r.rotation_euler.to_matrix() @ Vector(focus)
                + Vector((0, 0, (w - width) * cam.data.lens / 36))
            )
            for prop in ["rotation_euler", "location"]:
                r.keyframe_insert(data_path=prop, frame=state + dt)
    scene.frame_set(floor(state), subframe=state - floor(state))
    scene.render.filepath = str(dest.with_suffix(".part.png"))
    ts = time.monotonic()
    bpy.ops.render.render(write_still=True)
    os.replace(scene.render.filepath, dest)
    print("FRAME", f, round(time.monotonic() - ts, 2), flush=True)
