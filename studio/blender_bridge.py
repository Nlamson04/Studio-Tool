"""Run only inside Blender. Import generated GLB into a clean scene, light it, save .blend."""

import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :]
folder = Path(args[0])
source = Path(args[1])
render = bool(int(args[2]))
video = bool(int(args[3]))
size = int(args[4])
duration = float(args[5])
fps = int(args[6])
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
print("FX Studio Blender", bpy.app.version[:3], flush=True)
# The glTF importer maps seconds to frames using the scene FPS at import time.
scene.render.fps = fps
scene.render.fps_base = 1.0
scene.frame_start = 0
bpy.ops.import_scene.gltf(filepath=str(source))
scene.frame_set(0)
bpy.context.view_layer.update()
meshes = [o for o in scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
if not pts:
    raise RuntimeError("No mesh in imported GLB")
mn = Vector(tuple(min(p[i] for p in pts) for i in range(3)))
mx = Vector(tuple(max(p[i] for p in pts) for i in range(3)))
center = (mn + mx) / 2
scale = max(0.1, (mx - mn).length)
scene.frame_end = max(1, math.floor(duration * fps + 0.5) - 1)
print(
    "FX timeline",
    scene.frame_start,
    scene.frame_end,
    fps,
    "actions",
    [(a.name, tuple(a.frame_range)) for a in bpy.data.actions],
    flush=True,
)
# Use imported cinematic camera if present; otherwise add a studio camera.
cameras = [o for o in scene.objects if o.type == "CAMERA"]
if cameras:
    scene.camera = cameras[0]
else:
    bpy.ops.object.camera_add(location=center + Vector((0.9, -1.6, 0.65)) * scale)
    scene.camera = bpy.context.object
    scene.camera.rotation_euler = (center - scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.lens = 53
for name, offset, power, color in [
    ("Key", (1, -1, 1.7), 600, (0.75, 0.86, 1)),
    ("Fill", (-1, -0.35, 0.6), 340, (0.67, 0.46, 1)),
    ("Rim", (0, 1, 1.1), 850, (1, 0.8, 0.6)),
]:
    bpy.ops.object.light_add(type="AREA", location=center + Vector(offset) * scale)
    o = bpy.context.object
    o.name = name
    o.data.energy = power * scale**2 / 4
    o.data.shape = "DISK"
    o.data.size = scale
    o.data.color = color
    o.rotation_euler = (center - o.location).to_track_quat("-Z", "Y").to_euler()
world = bpy.data.worlds.new("FX Studio World")
if not world.node_tree:
    world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.055, 0.065, 0.09, 1)
bg.inputs[1].default_value = 0.35
scene.world = world
scene.render.engine = "CYCLES"
# Use the tested device only in this background scene. Never save user preferences.
device_file = Path(__file__).resolve().parents[1] / ".runtime/device.json"
if device_file.is_file():
    try:
        info = json.loads(device_file.read_text(encoding="utf8"))
        backend = info.get("backend", "cpu")
        types = (
            ("OPTIX", "CUDA")
            if backend.startswith("cu")
            else {"rocm": ("HIP",), "xpu": ("ONEAPI",)}.get(backend, ())
        )
        for kind in types:
            try:
                prefs = bpy.context.preferences.addons["cycles"].preferences
                prefs.compute_device_type = kind
                devices = prefs.get_devices_for_type(kind)
                gpus = [d for d in devices if d.type == kind]
                if gpus:
                    name = next((d.name for d in gpus if d.name == info["name"]), gpus[0].name)
                    for d in devices:
                        d.use = d.type == kind and d.name == name
                    scene.cycles.device = "GPU"
                    print("FX Cycles", kind, name, flush=True)
                    break
            except (RuntimeError, TypeError, ValueError) as e:
                print("FX Cycles", kind, e, flush=True)
        else:
            print("FX Cycles CPU", flush=True)
    except Exception as e:
        scene.cycles.device = "CPU"
        print("FX Cycles CPU", e, flush=True)
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = size
scene.render.resolution_y = size
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.frame_set(0)
bpy.ops.wm.save_as_mainfile(filepath=str(folder / "scene.blend"))
if render:
    scene.render.filepath = str(folder / "render.png")
    bpy.ops.render.render(write_still=True)
if video:
    frames = folder / "render-frames"
    frames.mkdir(exist_ok=True)
    scene.render.resolution_x = min(size, 512)
    scene.render.resolution_y = min(size, 512)
    scene.cycles.samples = 12
    scene.render.filepath = str(frames / "frame-")
    bpy.ops.render.render(animation=True)
