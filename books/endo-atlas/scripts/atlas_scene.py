"""
Endodontic Atlas · Blender scene helpers for print plates (mm scale, white page).

Builds on the shared studio3d library (look.setup_render, materials, voxel) with a print light rig:
a large soft key from upper front-left, a broad fill and a cool rim, sized for teeth of ~10–25 mm.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "studio3d", "blender"))
from look import setup_render  # noqa: E402


def scene(width_px, height_px, samples=96):
    sc = setup_render(1.0, samples, width_px, height_px)
    sc.cycles.transmission_bounces = 16
    sc.cycles.transparent_max_bounces = 16
    sc.cycles.max_bounces = 16
    sc.cycles.volume_bounces = 2
    sc.render.film_transparent = True
    sc.cycles.film_transparent_glass = True
    sc.view_settings.look = "AgX - Base Contrast"
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.9, 0.92, 0.95, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    return sc


def area(sc, name, loc, target, size, color, power):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "DISK"
    d.size = size
    d.color = color
    d.energy = power
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    return o


def print_rig(sc, target=(0, 0, 0), dist=80.0, k=1.0):
    t = Vector(target)
    area(sc, "key", t + Vector((-0.55, -0.75, 0.6)) * dist, t, dist * 0.6, (1.0, 0.96, 0.9), 9000 * k * (dist / 80) ** 2)
    area(sc, "fill", t + Vector((0.8, -0.5, -0.1)) * dist, t, dist * 0.8, (0.9, 0.95, 1.0), 3500 * k * (dist / 80) ** 2)
    area(sc, "rim", t + Vector((0.3, 0.9, 0.5)) * dist, t, dist * 0.4, (0.85, 0.95, 1.0), 6000 * k * (dist / 80) ** 2)


def camera(sc, pos, look, up=(0, 0, 1), lens=None, ortho=None, fstop=None):
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    p, l, u = Vector(pos), Vector(look), Vector(up)
    f = (l - p).normalized()
    r = f.cross(u).normalized()
    uu = r.cross(f)
    from mathutils import Matrix

    M = Matrix((r, uu, -f)).transposed()
    cam.matrix_world = Matrix.Translation(p) @ M.to_4x4()
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    if lens:
        cd.lens = lens
    if fstop:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (l - p).length
        cd.dof.aperture_fstop = fstop
    cd.clip_start = 0.5
    cd.clip_end = 2000
    return cam


def mesh_obj(sc, name, P, F, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(P).tolist(), [], np.asarray(F).tolist())
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def project(sc, cam, pts):
    """world points → pixel coordinates (x right, y down) in the render"""
    from bpy_extras.object_utils import world_to_camera_view

    W, H = sc.render.resolution_x, sc.render.resolution_y
    out = []
    for p in pts:
        c = world_to_camera_view(sc, cam, Vector(p))
        out.append([c.x * W, (1 - c.y) * H])
    return out


def render(sc, path):
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("rendered", path, flush=True)
