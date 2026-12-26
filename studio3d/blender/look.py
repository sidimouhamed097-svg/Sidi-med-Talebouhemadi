"""
Dt Sidi Studio · 3D library · the approved render look (permanent standard since Ep05).

- Cycles CPU, OIDN denoise, adaptive sampling, AgX "Medium High Contrast", transparent film:
  plates are RGBA PNGs that Remotion composites over the navy backdrop.
- Light rig "studio soft": warm key upper-left-front, teal rim behind, cool fill from below.
  Tuned for the 1 unit = 11 mm dental scale used by every episode.
- One physical camera with real depth of field; shots aim it with `aim_camera`.

Coordinates: shot files are written in three.js space (x, y up, z toward the viewer);
`to_b` converts to Blender (x, -z, y).
"""
import math

import bpy
from mathutils import Vector

NAVY_WORLD = (0.012, 0.02, 0.035, 1)


def to_b(p):
    """three.js (x, y, z) → Blender (x, -z, y)"""
    return (p[0], -p[2], p[1])


def setup_render(res=1.0, samples=64, width=1080, height=1920):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = int(width * res)
    scene.render.resolution_y = int(height * res)
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.threads_mode = "AUTO"
    scene.render.use_persistent_data = True
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015

    world = bpy.data.worlds.new("W")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = NAVY_WORLD
    bg.inputs[1].default_value = 0.6
    return scene


def area(scene, name, loc, rot, size, color, power):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size
    d.color = color
    d.energy = power
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o


def light_rig(scene):
    """the approved soft studio rig; returns (key, rim, fill)"""
    r = math.radians
    key = area(scene, "key", (-6, -7, 9), (r(40), 0, r(-35)), (6, 4), (1.0, 0.9, 0.78), 2600)
    rim = area(scene, "rim", (5, 8, 5), (r(-60), 0, r(150)), (5, 3), (0.5, 0.95, 0.9), 2200)
    fill = area(scene, "fill", (2, -6, -4), (r(120), 0, r(20)), (6, 6), (0.6, 0.7, 1.0), 450)
    return key, rim, fill


def camera(scene):
    cam_data = bpy.data.cameras.new("cam")
    cam_data.sensor_fit = "VERTICAL"
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam_data.dof.use_dof = True
    return cam


def aim_camera(cam, c):
    """c: {pos, look, fov?, focus?, fstop?} in three.js space (as written by the TS camera helpers)"""
    pos = Vector(to_b(c["pos"]))
    look = Vector(to_b(c["look"]))
    cam.location = pos
    cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle_y = math.radians(c.get("fov", 20))
    cam.data.dof.focus_distance = c.get("focus", (look - pos).length)
    cam.data.dof.aperture_fstop = c.get("fstop", 0.5)


def render_shots(scene, shots, out, apply_state, lo=0, hi=None, force=False):
    """render a list of shot states (None entries are skipped) to <out>/<name or fNNNN>.png"""
    import os

    os.makedirs(out, exist_ok=True)
    hi = len(shots) if hi is None else min(hi, len(shots))
    for i in range(lo, hi):
        st = shots[i]
        if st is None:
            continue
        fn = os.path.join(out, st.get("name", f"f{i:04d}") + ".png")
        if os.path.exists(fn) and not force:
            continue
        apply_state(st)
        scene.render.filepath = fn
        bpy.ops.render.render(write_still=True)
        print("rendered", fn, flush=True)
