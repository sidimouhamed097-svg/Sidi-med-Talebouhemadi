"""
Dt Sidi Studio · 3D library · preparing licensed anatomical tooth models (permanent standard since Ep05).

Turns a sculpted tooth (GLB, e.g. the University of Dundee scans in studio3d/models/dundee) into
render-ready vertex-coloured PLY meshes in the studio's tooth frame:
  Blender +Z occlusal, +X distal for a RIGHT-side tooth, -Y buccal; 1 unit = 11 mm.

  load(fn, faces)                 join + weld + decimate a GLB (CFG["glb"] is the folder)
  orient(obj, [turn, flip], w, top)  PCA long axis, crown = wider end, mesiodistal = crown's major axis
  tooth_colors(P, cej, perm, top) enamel / cervical / root vertex colours
  clip_below(P, F, z)             root growth stages (cut at a height)
  half / cap(P, F, axis, at, step, layer)  sectioned tooth with a dense, layer-coloured cut face
  layers(cej, perm, extra)        enamel, DEJ, dentin, pulp chamber and canals for cap()
  occlusal_map / thin / trace     groove depth map and centre lines (for HUD fissure tracers)
  heightfield(...)                thin layers that follow the occlusal surface (plaque, sealant)
  write(name, P, faces, cols)     PLY export into CFG["out"]

Usage:
    sys.path.insert(0, "<repo>/studio3d/blender")
    import teeth; teeth.CFG.update(glb=<glb dir>, out=<out dir>); from teeth import *
"""
import math
import os

import bpy  # noqa: I001 (bpy must load before bmesh)
import bmesh
import numpy as np
from mathutils import Matrix, Vector  # noqa: F401
from mathutils.bvhtree import BVHTree

U = 1 / 11.0  # units per mm
CFG = {"glb": ".", "out": "."}


def load(fn, target):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(CFG["glb"], fn))
    ms = [o for o in bpy.data.objects if o.type == "MESH"]
    bm = bmesh.new()
    for o in ms:
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5 * max(o.dimensions.length for o in ms))
    me = bpy.data.meshes.new("t")
    bm.to_mesh(me)
    bm.free()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new("t", me)
    bpy.context.scene.collection.objects.link(o)
    if len(me.polygons) > target:
        d = o.modifiers.new("d", "DECIMATE")
        d.ratio = target / len(me.polygons)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="d")
    return o


def orient(o, flips, width, top):
    me = o.data
    V = np.array([v.co[:] for v in me.vertices])
    c = V.mean(0)
    X = V - c
    w, ev = np.linalg.eigh(np.cov(X.T))
    ax = ev[:, np.argmax(w)]
    h = X @ ax
    lo, hi = h.min(), h.max()
    # crown end = the wider end
    def width_at(a, b):
        sel = X[(h > a) & (h < b)]
        r = sel - np.outer(sel @ ax, ax)
        return np.linalg.norm(r, axis=1).mean()
    span = hi - lo
    if (width_at(lo, lo + 0.3 * span) > width_at(hi - 0.3 * span, hi)) != bool(flips[1]):
        ax = -ax
        h = -h
        lo, hi = -hi, -lo
    # MD axis = major horizontal axis of the crown
    crown = X[h > hi - 0.35 * span]
    ch = crown - np.outer(crown @ ax, ax)
    w2, ev2 = np.linalg.eigh(np.cov(ch.T))
    md = ev2[:, np.argmax(w2)]
    md = md - ax * (md @ ax)
    md /= np.linalg.norm(md)
    bl = np.cross(ax, md)
    # flips[0]: turn (degrees) about the long axis — a rotation, so a left tooth stays a left tooth
    bl = np.cross(ax, md)
    a = math.radians(flips[0])
    md, bl = md * math.cos(a) + bl * math.sin(a), -md * math.sin(a) + bl * math.cos(a)
    R = np.stack([md, bl, ax])  # rows: new x, y, z (det +1)
    P = X @ R.T
    return P


def to_right(P):
    """natural left-tooth frame (mesial +X, buccal -Y, occlusal +Z) → right tooth: mirror X"""
    Q = P.copy()
    Q[:, 0] = -Q[:, 0]
    return Q


def write(name, P, faces, cols):
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], faces)
    me.update()
    if cols is not None:
        a = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([cols, np.ones((len(cols), 1))], 1).ravel().astype(np.float32))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.ply_export(filepath=os.path.join(CFG["out"], name + ".ply"), export_selected_objects=True, ascii_format=False,
                          export_normals=False, export_uv=False, export_colors="SRGB", apply_modifiers=False)
    bpy.data.objects.remove(o)
    print("wrote", name, len(P), "verts", flush=True)


# ------------------------------------------------------------------ colours (same palette as arch3d COL5)
def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


COL = {k: lin(v) for k, v in {
    "enamelPrimary": "#f6f4ef", "enamelPerm": "#f1e9d8", "cervical": "#e7d6b5", "root": "#dcc39a",
    "dentin": "#ddba86", "pulp": "#c04b58", "plaque": "#e2cf8e", "stain": "#6b3b16", "chalk": "#fffaf0",
    "lesion": "#8a5a2b", "dentinLesion": "#b98a4c", "incisal": "#dfe3e6",
}.items()}


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return a * (1 - t) + b * t


def tooth_colors(P, cej, perm, top):
    z = P[:, 2]
    en = COL["enamelPerm"] if perm else COL["enamelPrimary"]
    c = mix(en, COL["cervical"], 1 - sst(cej, cej + 0.2, z))
    c = mix(c, COL["incisal"], 0.3 * sst(top - 0.16, top - 0.02, z))
    root = mix(COL["root"], COL["dentin"], sst(cej - 0.1, cej + 0.04, z))
    return mix(root, c, sst(cej - 0.012, cej + 0.012, z))


def bm_of(P, F):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in P]
    for f in F:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bm.verts.index_update()
    return bm


def arrays(bm):
    bm.verts.index_update()
    P = np.array([v.co[:] for v in bm.verts])
    F = np.array([[v.index for v in f.verts] for f in bm.faces if len(f.verts) == 3] or np.zeros((0, 3), int))
    polys = [[v.index for v in f.verts] for f in bm.faces if len(f.verts) != 3]
    tri = [[p[0], p[i], p[i + 1]] for p in polys for i in range(1, len(p) - 1)]
    if tri:
        F = np.concatenate([F.reshape(-1, 3), np.array(tri)])
    return P, F


def clip_below(P, F, zc):
    """remove the part below zc (a developing root) and close the open end"""
    bm = bm_of(P, F)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, zc), plane_no=(0, 0, 1), clear_inner=True)
    edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    out = arrays(bm)
    bm.free()
    return out


def half(P, F, axis, at):
    """keep the side axis > at (an open shell, capped separately by cap())"""
    no = [0, 0, 0]
    no[axis] = 1
    co = [0, 0, 0]
    co[axis] = at
    bm = bm_of(P, F)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=True)
    out = arrays(bm)
    bm.free()
    return out


def cap(P, F, axis, at, step, layer):
    """dense section face in the plane axis=at, coloured enamel / dentin / pulp by depth below the
    tooth surface (and any lesion `layer` adds)"""
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    ua, va = [i for i in range(3) if i != axis]
    lo = P.min(0) - step
    hi = P.max(0) + step
    us = np.arange(lo[ua], hi[ua], step)
    vs = np.arange(lo[va], hi[va], step)
    nu, nv = len(us), len(vs)
    inside = np.zeros((nv, nu), bool)
    dist = np.zeros((nv, nu))
    d_u = Vector([1 if i == ua else 0 for i in range(3)])
    for j, v in enumerate(vs):
        for i, u in enumerate(us):
            p = [0.0, 0.0, 0.0]
            p[axis] = at
            p[ua] = u
            p[va] = v
            q = Vector(p)
            n = 0
            o = q.copy()
            for _ in range(12):
                hit = bvh.ray_cast(o, d_u)
                if hit[0] is None:
                    break
                n += 1
                o = hit[0] + d_u * 1e-5
            if n % 2 == 1:
                inside[j, i] = True
                dist[j, i] = bvh.find_nearest(q)[3]
    # local thickness (for the canals): max depth nearby
    import scipy.ndimage as nd
    dmax = nd.maximum_filter(dist, size=int(0.26 / step))
    rmax = nd.maximum_filter(dist, size=(1, int(0.3 / step)))  # across the root only (rows run along z)
    grid = np.zeros((nv, nu, 3))
    grid[..., axis] = at
    grid[..., ua] = us[None, :]
    grid[..., va] = vs[:, None]
    keep = nd.binary_dilation(inside)
    # snap rim points (outside) onto the surface, staying in the plane
    for j, i in zip(*np.nonzero(keep & ~inside)):
        q = Vector(grid[j, i])
        c = bvh.find_nearest(q)[0]
        if c is not None:
            c = np.array(c[:])
            c[axis] = at
            grid[j, i] = c
    cols = layer(grid, dist, (dmax, rmax), inside)
    idx = -np.ones((nv, nu), int)
    idx[keep] = np.arange(keep.sum())
    faces = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c_, d = idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]
            if min(a, b, c_, d) >= 0 and (inside[j, i] or inside[j, i + 1] or inside[j + 1, i + 1] or inside[j + 1, i]):
                faces.append([a, d, c_] if axis == 1 else [a, b, c_])
                faces.append([a, c_, b] if axis == 1 else [a, c_, d])
    return grid[keep], np.array(faces), cols[keep]


def layers(cej, perm, extra=None):
    def f(grid, dist, dmax, inside):
        import scipy.ndimage as nd
        dmax, rmax = dmax
        z = grid[..., 2]
        rng = np.random.default_rng(3)
        crownk = sst(cej - 0.02, cej + 0.06, z)
        e = (0.05 + 0.1 * sst(cej, cej + 0.5, z)) if perm else (0.035 + 0.04 * sst(cej, cej + 0.35, z))
        enk = sst(e + 0.004, e - 0.004, dist) * (crownk > 0.5)  # soft dentino-enamel junction
        enamel = enk > 0.5
        en = COL["enamelPerm"] if perm else COL["enamelPrimary"]
        # enamel: translucent toward the surface, rods faintly visible; dentin: warm, tubules toward the pulp
        enc = mix(en * 0.97, en, sst(0, e, dist))
        den = mix(COL["dentin"] * 1.04, COL["dentin"] * 0.9, sst(0.0, 0.25, dist))
        c = mix(den, enc, enk)
        c = mix(c, COL["root"], (1 - enk) * (1 - crownk) * 0.35)
        # pulp: chamber under the cusps, canals in the roots (a predentin rim, darker core)
        thr = np.where(z > cej - 0.05, np.maximum(0.2 if perm else 0.15, 0.64 * dmax), np.maximum(0.03, rmax - 0.025))
        pk = sst(thr - 0.006, thr + 0.006, dist) * (dmax > 0.05)
        pulp = mix(COL["pulp"] * 1.1, COL["pulp"] * 0.7, sst(thr, thr + 0.12, dist))
        c = mix(c, mix(COL["dentin"] * 0.82, pulp, sst(thr + 0.004, thr + 0.016, dist)), pk)
        n = nd.gaussian_filter(rng.random(z.shape), 1.2)
        n = (n - n.mean()) / (n.std() + 1e-9)
        c = c * (1 + 0.025 * n[..., None])
        c = np.clip(c, 0, 1)
        if extra is not None:
            c = extra(grid, dist, enamel, c)
        return c
    return f


# ------------------------------------------------------------------ occlusal map of the 6 (grooves)
def occlusal_map(P, F, cej, step=0.004):
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    xs = np.arange(P[:, 0].min(), P[:, 0].max(), step)
    ys = np.arange(P[:, 1].min(), P[:, 1].max(), step)
    H = np.full((len(ys), len(xs)), np.nan)
    N = np.zeros((len(ys), len(xs), 3))
    top = P[:, 2].max() + 0.1
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            h = bvh.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)))
            if h[0] is not None:
                H[j, i] = h[0].z
                N[j, i] = h[1][:]
    import scipy.ndimage as nd
    valid = ~np.isnan(H) & (N[..., 2] > 0.25)
    Hf = np.where(valid, H, cej)
    r = int(0.075 / step)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (xx ** 2 + yy ** 2) <= r * r
    E = nd.grey_erosion(nd.grey_dilation(Hf, footprint=disk), footprint=disk)  # closing: bridge the grooves
    D = np.where(valid, E - Hf, 0)
    zt = np.nanmax(H)
    table = valid & (Hf > zt - 0.28)
    return xs, ys, Hf, E, D, table, N


def thin(mask):
    """Zhang–Suen thinning → 1-pixel skeleton"""
    m = mask.astype(np.uint8).copy()
    changed = True
    while changed:
        changed = False
        for it in range(2):
            p = np.pad(m, 1)
            P2, P3, P4, P5 = p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:], p[2:, 2:]
            P6, P7, P8, P9 = p[2:, 1:-1], p[2:, :-2], p[1:-1, :-2], p[:-2, :-2]
            nb = [P2, P3, P4, P5, P6, P7, P8, P9]
            B = sum(n.astype(int) for n in nb)
            seq = nb + [P2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(int) for i in range(8))
            if it == 0:
                c = (P2 * P4 * P6 == 0) & (P4 * P6 * P8 == 0)
            else:
                c = (P2 * P4 * P8 == 0) & (P2 * P6 * P8 == 0)
            rm = (m == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if rm.any():
                m[rm] = 0
                changed = True
    return m.astype(bool)


def trace(skel):
    """skeleton pixels → polylines (pixel coords), walking from end points / junctions"""
    pts = set(zip(*np.nonzero(skel)))
    nbr = lambda p: [(p[0] + a, p[1] + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and (p[0] + a, p[1] + b) in pts]
    deg = {p: len(nbr(p)) for p in pts}
    seen = set()
    lines = []
    starts = [p for p in pts if deg[p] != 2] or list(pts)[:1]
    for s0 in starts:
        for n in nbr(s0):
            if (s0, n) in seen:
                continue
            line = [s0, n]
            seen.add((s0, n))
            seen.add((n, s0))
            prev, cur = s0, n
            while deg.get(cur, 0) == 2:
                nx = [q for q in nbr(cur) if q != prev]
                if not nx:
                    break
                prev, cur = cur, nx[0]
                if (prev, cur) in seen:
                    break
                seen.add((prev, cur))
                seen.add((cur, prev))
                line.append(cur)
            lines.append(line)
    return [l for l in lines if len(l) > 3]


def heightfield(xs, ys, top, bottom, mask, colfn):
    nv, nu = mask.shape
    idx = -np.ones(mask.shape, int)
    idx[mask] = np.arange(mask.sum())
    X, Y = np.meshgrid(xs, ys)
    Pt = np.stack([X[mask], Y[mask], top[mask]], 1)
    faces = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = idx[j, i], idx[j, i + 1], idx[j + 1, i + 1], idx[j + 1, i]
            if min(a, b, c, d) >= 0:
                faces += [[a, b, c], [a, c, d]]
    # a skirt down to `bottom` along the rim keeps it closed enough for clean shading
    n = len(Pt)
    Pb = np.stack([X[mask], Y[mask], bottom[mask]], 1)
    rim = mask & ~__import__("scipy.ndimage", fromlist=["x"]).binary_erosion(mask)
    P = np.concatenate([Pt, Pb])
    F = list(faces)
    for j in range(nv - 1):
        for i in range(nu - 1):
            for (j1, i1, j2, i2) in ((j, i, j, i + 1), (j, i, j + 1, i)):
                if rim[j1, i1] and rim[j2, i2]:
                    a, b = idx[j1, i1], idx[j2, i2]
                    F += [[a, b, b + n], [a, b + n, a + n]]
    C = colfn(P)
    return P, np.array(F), C
