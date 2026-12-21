"""
Dt Sidi Studio · 3D library · endodontic instruments built to their real specifications.

  resample(path, step)                           even spacing along a polyline (mm)
  sweep_file(name, path, tip_d, taper, ...)      a file following a canal path: twisted fluted blade (16 mm),
                                                  then a straight shank along the exit tangent
  handle_iso(name, base, direction, iso)         ISO-colour hand-file handle
  stop(name, at, direction)                      silicone rubber stop (marks the working length)
  tube_sdf(path, radii, origin, step, shape)     SDF of a tapered tube around a path (prepared canal shape)

ISO 3630-1: tip diameter = size/100 mm, standard taper .02 (0.02 mm per mm), cutting part 16 mm.
ISO colour code: 06 pink, 08 grey, 10 purple, 15 white, 20 yellow, 25 red, 30 blue, 35 green, 40 black.
"""
import math

import bpy
import numpy as np

ISO_COL = {6: (0.95, 0.55, 0.65, 1), 8: (0.5, 0.5, 0.52, 1), 10: (0.42, 0.16, 0.55, 1), 15: (0.93, 0.93, 0.9, 1),
           20: (0.95, 0.8, 0.12, 1), 25: (0.8, 0.08, 0.08, 1), 30: (0.12, 0.3, 0.8, 1), 35: (0.1, 0.6, 0.25, 1),
           40: (0.05, 0.05, 0.05, 1)}


def resample(path, step=0.03):
    p = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1)


def _frames(p):
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.cross(t[0], [0, 0, 1.0] if abs(t[0][2]) < 0.9 else [1.0, 0, 0])
    n /= np.linalg.norm(n)
    N = [n]
    for i in range(1, len(p)):
        v = N[-1] - t[i] * (N[-1] @ t[i])
        N.append(v / np.linalg.norm(v))
    N = np.array(N)
    B = np.cross(t, N)
    return t, N, B


def sweep_file(name, path, tip_d, taper, mat, blade=16.0, shank_len=12.0, kind="K", pitch=1.1, flutes=4):
    """path: tip → coronal (mm). kind 'K': twisted square section (corners + flats);
    'NiTi': S-shaped section with 2 helical flutes (larger pitch); 'smooth': plain taper (shank-like)"""
    p = resample(path, 0.02)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    if s[-1] < blade + shank_len:  # extend straight along the exit tangent
        d = p[-1] - p[-8]
        d /= np.linalg.norm(d)
        extra = np.arange(0.02, blade + shank_len - s[-1] + 0.02, 0.02)
        p = np.concatenate([p, p[-1] + extra[:, None] * d])
        s = np.concatenate([s, s[-1] + extra])
    t, N, B = _frames(p)
    m = 24
    verts, faces = [], []
    rmax = tip_d / 2 + taper / 2 * blade
    for i in range(len(p)):
        z = s[i]
        if z <= blade:
            r = tip_d / 2 + taper / 2 * z
            tw = z * 2 * math.pi / pitch
        else:
            r = max(rmax, 0.3) if z > blade + 0.5 else rmax
            tw = None
        for k in range(m):
            a = 2 * math.pi * k / m
            if tw is None or kind == "smooth":
                rr = r
            elif kind == "K":
                rr = r * (0.66 + 0.34 * abs(math.cos(2 * (a - tw))) ** 3)  # 4 cutting edges
            else:
                rr = r * (0.55 + 0.45 * abs(math.cos(a - tw)) ** 1.5)  # S-section, 2 flutes
            if z < 0.06:
                rr *= max(z / 0.06, 0.15)  # rounded, non-cutting tip
            v = p[i] + rr * (math.cos(a) * N[i] + math.sin(a) * B[i])
            verts.append(v)
    for i in range(len(p) - 1):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            faces.append((a, b, b + m, a + m))
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.array(verts).tolist(), [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    end = p[-1]
    dirn = p[-1] - p[-10]
    return ob, end, dirn / np.linalg.norm(dirn), p, s


def _cyl(name, a, d, r, length, mat, bevel=0.0, verts=48):
    from mathutils import Vector

    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=length, location=tuple(np.asarray(a) + np.asarray(d) * length / 2))
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    if bevel:
        mod = o.modifiers.new("b", "BEVEL")
        mod.width = bevel
        mod.segments = 4
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def handle_iso(name, base, direction, iso, mat_fn):
    """hand-file handle (≈ Ø3.2 × 10 mm) in the ISO colour"""
    return _cyl(name, base, direction, 1.6, 10.0, mat_fn(name + "M", ISO_COL[iso]), bevel=0.6)


def latch(name, base, direction, mat):
    """engine-driven file: shank + latch (Ø2.35 mm)"""
    return _cyl(name, base, direction, 1.175, 9.0, mat, bevel=0.2)


def stop(name, at, direction, mat):
    """silicone stop marking the working length at the reference point"""
    return _cyl(name, np.asarray(at) - np.asarray(direction) * 0.35, direction, 1.25, 0.7, mat, bevel=0.15)


def tube_sdf(path, radii, origin, step, shape, band=1.5):
    """SDF (mm) of a tapered tube of radius radii[i] around path[i] (dense path); computed in a band"""
    from scipy.spatial import cKDTree

    path = np.asarray(path)
    radii = np.asarray(radii)
    tree = cKDTree(path)
    lo = path.min(0) - radii.max() - band
    hi = path.max(0) + radii.max() + band
    i0 = np.clip(np.floor((lo - origin) / step).astype(int), 0, None)
    i1 = np.minimum(np.ceil((hi - origin) / step).astype(int), np.array(shape))
    out = np.full(shape, band, np.float32)
    g = np.meshgrid(*[origin[k] + step * np.arange(i0[k], i1[k]) for k in range(3)], indexing="ij")
    q = np.stack([x.ravel() for x in g], 1)
    d, j = tree.query(q, k=6)
    val = (d - radii[j]).min(1)
    out[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = np.minimum(val.reshape(g[0].shape), band)
    return out
