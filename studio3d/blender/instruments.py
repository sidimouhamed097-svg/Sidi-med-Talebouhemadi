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


# ---------------------------------------------------------------- v2: instruments modelled to catalogue proportions
def _basis(d):
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    n = np.cross(d, a)
    n /= np.linalg.norm(n)
    return d, n, np.cross(d, n)


def lathe(name, base, direction, zs, rfun, mat, m=64, cap=True):
    """solid of revolution along `direction` from `base`: radius rfun(z, angle) (z in mm from base)"""
    d, n, b = _basis(direction)
    base = np.asarray(base, float)
    verts, faces = [], []
    for z in zs:
        for k in range(m):
            a = 2 * math.pi * k / m
            r = rfun(z, a)
            verts.append(base + d * z + r * (math.cos(a) * n + math.sin(a) * b))
    L = len(zs)
    for i in range(L - 1):
        for k in range(m):
            p, q = i * m + k, i * m + (k + 1) % m
            faces.append((p, q, q + m, p + m))
    if cap:
        verts += [base + d * zs[0], base + d * zs[-1]]
        c0, c1 = len(verts) - 2, len(verts) - 1
        for k in range(m):
            faces.append((c0, (k + 1) % m, k))
            faces.append((c1, (L - 1) * m + k, (L - 1) * m + (k + 1) % m))
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.array(verts).tolist(), [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def hand_handle(name, base, direction, iso, mat_fn):
    """ISO hand-file handle: ≈ Ø3.6 × 11 mm, metal ferrule, 12 grip flutes, domed end, colour = ISO size"""
    zs = np.linspace(0, 11.5, 140)

    def r(z, a):
        if z < 1.0:  # ferrule (crimped metal collar)
            return 0.55 + 0.35 * z
        body = 1.8 - 0.12 * np.exp(-((z - 6.5) / 2.2) ** 2)  # slight waist
        rib = 0.07 * (0.5 + 0.5 * math.cos(12 * a)) if 2.0 < z < 10.0 else 0.0
        dome = math.sqrt(max(0.0, 1 - ((z - 10.3) / 1.2) ** 2)) if z > 10.3 else 1.0
        return max((body + rib) * dome, 0.02)

    return lathe(name, base, direction, zs, r, mat_fn(name + "M", ISO_COL[iso]), m=96)


def stop_disc(name, at, direction, mat):
    """silicone stop: Ø4 mm × 0.9 mm disc with a rounded rim, centred on the shaft"""
    d = np.asarray(direction) / np.linalg.norm(direction)
    zs = np.linspace(0, 0.9, 16)
    return lathe(name, np.asarray(at) - d * 0.45, d, zs,
                 lambda z, a: 2.0 - 0.25 * (1 - math.sin(math.pi * z / 0.9)), mat, m=64)


def ra_shank(name, base, direction, mat_metal, mat_ring, rings=((0.8, 0.08, 0.08, 1),), mat_fn=None):
    """latch-type (RA) shank Ø2.35 mm for engine files, with the colour-coded plastic ring"""
    zs = np.linspace(0, 13.0, 160)

    def r(z, a):
        if z < 0.8:  # short neck from the blade into the shank
            return 0.45 + (1.0 - 0.45) * (z / 0.8)
        if z < 2.5:
            return 1.0
        if 2.5 <= z < 6.5:  # plastic ring
            return 1.55
        if 11.0 < z < 11.8:  # latch groove
            return 0.85
        if z > 11.8 and abs(math.sin(a)) > 0.8:  # flat at the end
            return 0.9
        return 1.175

    ob = lathe(name, base, direction, zs, r, mat_metal, m=72)
    if mat_fn:
        lathe(name + "R", np.asarray(base) + np.asarray(direction) / np.linalg.norm(direction) * 2.5, direction,
              np.linspace(0, 4.0, 30), lambda z, a: 1.56, mat_fn(name + "RM", rings[0]), m=72)
    return ob


def round_bur(name, tip, direction, mat_head, mat_shank, head_d=1.4, blades=8):
    """carbide round bur, FG: head Ø1.4 mm (ISO 014) with 8 blades, neck Ø0.6, shank Ø1.6, 19 mm overall.
    `tip` = deepest point of the head; `direction` = from the head toward the shank"""
    R = head_d / 2
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    centre = np.asarray(tip) + d * R

    def rh(z, a):  # z from -R..R along the axis through the head centre
        s = math.sqrt(max(R * R - z * z, 0.0))
        blade = 1 - 0.2 * max(0.0, math.cos(blades * a + 2.2 * z)) ** 8  # spiral flutes
        return s * blade

    zs = np.concatenate([np.linspace(-R, R * 0.92, 90)])
    lathe(name + "H", centre, d, zs, rh, mat_head, m=128, cap=False)
    zs2 = np.linspace(R * 0.6, 19.0 - R, 160)

    def rs(z, a):
        if z < 2.6:
            return 0.3 + 0.1 * z / 2.6  # neck
        if z < 4.0:
            return 0.4 + (0.8 - 0.4) * (z - 2.6) / 1.4  # flare
        return 0.8  # FG shank Ø1.6

    return lathe(name, centre, d, zs2, rs, mat_shank, m=64)


def safety_tip_bur(name, tip, direction, mat_head, mat_shank, length=9.0, d0=0.9, d1=1.3, blades=6):
    """tapered carbide bur with a non-cutting rounded tip (safety-tip, for refining walls without
    touching the floor): cutting length 9 mm, FG shank, 21 mm overall"""
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    zs = np.linspace(0, 21.0, 420)

    def r(z, a):
        if z < length:
            core = d0 / 2 + (d1 - d0) / 2 * z / length
            if z < 0.45:  # smooth dome, no blades
                return core * math.sqrt(max(z / 0.45, 0.0)) ** 0.6 + 1e-3
            return core * (1 - 0.1 * max(0.0, math.cos(blades * a - z * 2 * math.pi / 2.4)) ** 4)
        if z < length + 1.5:
            return d1 / 2 + (0.8 - d1 / 2) * (z - length) / 1.5
        return 0.8

    head = lathe(name, tip, d, zs, r, mat_head, m=120)
    return head


def explorer_dg16(name, tip, direction, mat, bend=(0.0, 0.0, 0.0)):
    """endodontic explorer (DG-16 type): long straight, finely pointed working end (Ø0.1 → 1.0 mm over 14 mm)
    with a gentle bend toward the handle"""
    d = np.asarray(direction, float)
    d /= np.linalg.norm(d)
    s = np.linspace(0, 40.0, 700)
    bend = np.asarray(bend, float)
    path = np.asarray(tip) + s[:, None] * d + (np.clip(s - 12.0, 0, None) ** 2)[:, None] * bend
    radii = 0.05 + 0.55 * np.clip(s / 16.0, 0, 1) ** 0.85
    t, N, B = _frames(path)
    m = 32
    verts, faces = [], []
    for i in range(len(path)):
        for k in range(m):
            a = 2 * math.pi * k / m
            verts.append(path[i] + radii[i] * (math.cos(a) * N[i] + math.sin(a) * B[i]))
    for i in range(len(path) - 1):
        for k in range(m):
            p, q = i * m + k, i * m + (k + 1) % m
            faces.append((p, q, q + m, p + m))
    verts.append(path[-1])
    c = len(verts) - 1
    for k in range(m):  # closed end
        faces.append((c, (len(path) - 1) * m + k, (len(path) - 1) * m + (k + 1) % m))
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.array(verts).tolist(), [], faces)
    me.update()
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob
