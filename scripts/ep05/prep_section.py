"""
Ep05 · the jaw section's cut faces (bone + gingiva), built against the real (licensed) teeth.

The section runs along the arch curve (the buccal half removed, the cut facing the camera). The faces
are dense vertex-coloured sheets just in front of the cut, with histology-inspired layers:
  bone: thick inferior cortex, thin lateral cortex, lamina dura lining every socket and crypt,
        trabecular (cancellous) bone with red-marrow spaces; the inferior alveolar canal cut
        lengthwise with its neurovascular bundle (nerve, artery, vein);
  soft tissue: periodontal ligament around the roots, dental follicle filling the premolar crypts
        (a lining in the 6's crypt, which the moving 6 occupies), gingiva with epithelium over
        connective tissue.
Usage: python scripts/ep05/prep_section.py <meshDir (prepared, with placements.json)>
Writes bonecap_0.ply, bonecap_1.ply, gumcap.ply into the same folder.
"""
import json
import math
import os
import sys

import bpy  # noqa: F401  (bmesh/mathutils need bpy loaded)
import numpy as np
import scipy.ndimage as nd
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

MESH = sys.argv[1]
PL = json.load(open(os.path.join(MESH, "placements.json")))
PLACES = {p["id"]: p for p in PL["places"]}
GERMS = PL["germs"]
Z0, K = 1.2, 0.72  # arch curve z = Z0 - K x² (three.js frame, arch3d.ts)
STEP = 0.005
EPS = 0.004  # sheet sits this far in front of the cut


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


COL = {k: lin(v) for k, v in {
    "cortex": "#efe4cc", "trab": "#e0c9a2", "marrow": "#b0685a", "marrowFat": "#d8b47e", "laminaDura": "#f4ecda",
    "pdl": "#c98582", "follicle": "#e6b9b2", "nerve": "#f1d996", "artery": "#b0242c", "vein": "#5b3c78",
    "canalFat": "#e6cd8c", "epith": "#f9cdc6", "gumCT": "#efaaa6", "gumVessel": "#a9343e",
}.items()}


def sst(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, float)[..., None]
    return a * (1 - t) + b * t


# ------------------------------------------------------------------ arch curve
xs_tab = np.linspace(0, 3.0, 30001)
ds = np.sqrt(1 + (2 * K * xs_tab) ** 2)
arc = np.concatenate([[0], np.cumsum((ds[1:] + ds[:-1]) / 2 * np.diff(xs_tab))])


def x_at(s):
    return np.interp(s, arc, xs_tab)


def to_local(pid, X, Y, Z):
    """three.js world → a tooth's frame (arch3d toLocal)"""
    P = PLACES[pid]
    c, s = math.cos(P["rotY"]), math.sin(P["rotY"])
    dx, dz = X - P["pos"][0], Z - P["pos"][2]
    return dx * c - dz * s, Y, dx * s + dz * c


def smax(a, b, k):
    """smooth maximum (arch3d smax = -smin(-a, -b))"""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * k * 0.25


def ell(px, py, pz, c, r):
    q = np.sqrt(((px - c[0]) / r[0]) ** 2 + ((py - c[1]) / r[1]) ** 2 + ((pz - c[2]) / r[2]) ** 2)
    return (q - 1) * min(r)


# ------------------------------------------------------------------ the real teeth, placed (Blender frame)
def load_ply(name):
    bpy.ops.wm.ply_import(filepath=os.path.join(MESH, name + ".ply"))
    o = bpy.context.selected_objects[0]
    P = np.array([v.co[:] for v in o.data.vertices])
    F = [tuple(p.vertices) for p in o.data.polygons]
    bpy.data.objects.remove(o)
    return P, F


def placed(P, pid, local_off=(0, 0, 0)):
    """tooth-local Blender coords → world Blender coords (render.py tooth_loc)"""
    pl = PLACES[pid]
    th = pl["rotY"]
    c, s = math.cos(th), math.sin(th)
    ox, oy, oz = local_off
    X, Y = P[:, 0], P[:, 1]
    loc = np.array([pl["pos"][0], -pl["pos"][2], pl["pos"][1]])
    W = np.stack([X * c - Y * s, X * s + Y * c, P[:, 2]], 1) + loc
    return W


teeth = []
for tid in ["C", "D", "E"]:
    P, F = load_ply(f"tooth_{tid}")
    W = placed(P, tid)
    teeth.append((tid, (BVHTree.FromPolygons([tuple(p) for p in W], F), W.min(0), W.max(0))))
germ_bvh = []
for g in GERMS:
    P, F = load_ply(f"germ_{g['s']:.2f}")
    pl = PLACES[g["id"]]
    c, s = math.cos(pl["rotY"]), math.sin(pl["rotY"])
    ox, oy, oz = g["off"]
    wx = pl["pos"][0] + ox * c + oz * s
    wz = pl["pos"][2] - ox * s + oz * c
    th = pl["rotY"]
    W = np.stack([P[:, 0] * math.cos(th) - P[:, 1] * math.sin(th), P[:, 0] * math.sin(th) + P[:, 1] * math.cos(th), P[:, 2]], 1) + np.array([wx, -wz, oy])
    germ_bvh.append((BVHTree.FromPolygons([tuple(p) for p in W], F), W.min(0), W.max(0)))


def inside_dist(meshes, pts):
    """per point: inside any mesh (ray parity) and distance to the nearest surface (points in each
    mesh's bounding box only)"""
    ins = np.zeros(len(pts), bool)
    dist = np.full(len(pts), 9.0)
    up = Vector((0, 0, 1))
    for b, lo, hi in meshes:
        sel = np.nonzero(np.all((pts > lo - 0.05) & (pts < hi + 0.05), axis=1))[0]
        for i in sel:
            q = Vector(pts[i])
            hit = b.find_nearest(q)
            dist[i] = min(dist[i], hit[3])
            n, o = 0, q.copy()
            for _ in range(10):
                h = b.ray_cast(o, up)
                if h[0] is None:
                    break
                n += 1
                o = h[0] + up * 1e-5
            if n % 2:
                ins[i] = True
    return ins, dist


# ------------------------------------------------------------------ the grid on the cut surface
sC, s6 = PLACES["C"]["s"], PLACES["6"]["s"]
s0, s1 = sC - 0.15, s6 + 0.51 + 0.015 + 0.75
S = np.arange(s0 - 0.15, s1 + 0.15, STEP)
Yv = np.arange(-2.2, 0.45, STEP)
SS, YY = np.meshgrid(S, Yv)  # rows: y, columns: s
Xw = x_at(SS)
dfz = -2 * K * Xw
nrm = np.sqrt(1 + dfz ** 2)
Zw = Z0 - K * Xw ** 2


def at_d(d):
    """three.js world coords of the grid, offset d along the curve normal (+ buccal)"""
    return Xw + d * (-dfz) / nrm, YY, Zw + d / nrm


def to_b(X, Y, Z):
    return np.stack([X, -Z, Y], -1)


X0, Y0, Z0w = at_d(-0.01)  # sample just behind the cut (inside the kept half)

# bone outline (analytic, as arch3d boneSdf at the cut), the canal, the crypts
hw = 0.47 + 0.08 * sst(-0.3, -1.2, YY)
qx = 0 - hw + 0.2
qy = np.abs(YY + 1.12) - 0.98 + 0.2
rr = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - 0.2
bsd = smax(rr, np.maximum(s0 - SS, SS - s1), 0.12)
outline = bsd < 0
canal = np.abs(YY + 1.72) < 0.098
crypt_g = np.zeros_like(outline)
for g in GERMS:
    lx, ly, lz = to_local(g["id"], X0, Y0, Z0w)
    crypt_g |= ell(lx, ly, lz, [g["off"][0], g["off"][1] + 0.32 * g["s"], g["off"][2]], [0.4 * g["s"], 0.42 * g["s"], 0.36 * g["s"]]) < 0


def crypt6(open_):
    lx, ly, lz = to_local("6", X0, Y0, Z0w)
    yc = -1.38 + 0.45 * open_
    m = ell(lx, ly, lz, [0, yc + 0.38, 0], [0.62, 0.5 + 0.2 * open_, 0.5]) < 0
    if open_:
        m |= (np.abs(lx) < 0.56) & (ly > yc + 0.2)
    return m


# teeth (only points near them are queried)
pts_b = to_b(X0, Y0, Z0w)
near = outline | (YY > -0.6)
idx = np.nonzero(near.ravel())[0]
ins_t, dist_t = inside_dist([b for _, b in teeth], pts_b.reshape(-1, 3)[idx])
tooth_in = np.zeros(outline.size, bool)
tooth_d = np.full(outline.size, 9.0)
tooth_in[idx], tooth_d[idx] = ins_t, dist_t
tooth_in = tooth_in.reshape(outline.shape)
tooth_d = tooth_d.reshape(outline.shape)
idx = np.nonzero(crypt_g.ravel())[0]
ins_g, _ = inside_dist(germ_bvh, pts_b.reshape(-1, 3)[idx])
germ_in = np.zeros(outline.size, bool)
germ_in[idx] = ins_g
germ_in = germ_in.reshape(outline.shape)

# gingiva: inside the procedural section gingiva (ray parity on its mesh), above the bone
gP, gF = load_ply("gumcut")
gb = (BVHTree.FromPolygons([tuple(p) for p in gP], gF), gP.min(0), gP.max(0))
gum = np.zeros(outline.size, bool)
cand = np.nonzero(((YY > -0.4) & (YY < 0.4)).ravel())[0]
gi, _ = inside_dist([gb], pts_b.reshape(-1, 3)[cand])
gum[cand] = gi
gum = gum.reshape(outline.shape)

rng = np.random.default_rng(11)


def trabecular(shape):
    """cancellous bone: a Voronoi strut network (pores ≈ 0.5–1 mm) with marrow between"""
    n = int(shape[0] * shape[1] * STEP * STEP / (0.05 ** 2))
    seeds = np.stack([rng.uniform(S[0], S[-1], n), rng.uniform(Yv[0], Yv[-1], n)], 1)
    tree = cKDTree(seeds)
    d, _ = tree.query(np.stack([SS.ravel(), YY.ravel()], 1), k=2)
    edge = (d[:, 1] - d[:, 0]).reshape(shape)
    jitter = nd.gaussian_filter(rng.random(shape), 2.5)
    jitter = (jitter - jitter.mean()) / jitter.std()
    strut = nd.gaussian_filter(1 - sst(0.006, 0.014, edge + 0.004 * jitter), 0.8)
    # secondary fine struts inside the larger spaces
    n2 = n * 4
    seeds2 = np.stack([rng.uniform(S[0], S[-1], n2), rng.uniform(Yv[0], Yv[-1], n2)], 1)
    d2, _ = cKDTree(seeds2).query(np.stack([SS.ravel(), YY.ravel()], 1), k=2)
    e2 = (d2[:, 1] - d2[:, 0]).reshape(shape)
    strut = np.maximum(strut, 0.75 * nd.gaussian_filter(1 - sst(0.002, 0.006, e2), 0.6) * (jitter > -0.3))
    fat = sst(0.3, 0.9, nd.gaussian_filter(rng.random(shape), 18) * 8 - 3.6)
    return strut, fat


strut, fat = trabecular(outline.shape)
noise = nd.gaussian_filter(rng.random(outline.shape), 1.0)
noise = (noise - noise.mean()) / noise.std()


def build(open_):
    c6 = crypt6(open_)
    holes = canal | crypt_g | c6
    bone = outline & ~holes & ~tooth_in & ~(tooth_d < 0.02)
    pdl = outline & ~holes & ~tooth_in & (tooth_d < 0.02)
    # distances inside the bone to the exterior (outer cortex) and to the holes (lamina dura)
    d_ext = nd.distance_transform_edt(outline) * STEP
    d_hole = nd.distance_transform_edt(~(holes | tooth_in | pdl)) * STEP
    inferior = sst(-1.6, -2.0, YY)  # the inferior border's cortex is the thickest
    cort_t = 0.05 + 0.17 * inferior
    cortex = sst(cort_t + 0.008, cort_t - 0.008, d_ext)
    lamina = sst(0.018, 0.008, d_hole)
    c = mix(COL["marrow"], COL["marrowFat"], fat * 0.6) * (1 + 0.06 * noise[..., None])
    dense = sst(0.25, 0.04, np.minimum(d_ext, d_hole + 0.06))  # bone densifies toward the cortices
    c = mix(c, COL["trab"] * (1 + 0.03 * noise[..., None]), np.clip(strut + 0.7 * dense, 0, 1))
    c = mix(c, COL["cortex"] * (1 + 0.02 * noise[..., None]), cortex)
    c = mix(c, COL["laminaDura"], lamina * (1 - cortex))
    # cortical lamellae: faint bands parallel to the surface
    c = c * (1 + 0.025 * np.sin(d_ext / 0.012)[..., None] * cortex[..., None])
    col = np.where(bone[..., None], c, 0)
    col = np.where(pdl[..., None], COL["pdl"] * (1 + 0.04 * noise[..., None]), col)
    # canal: neurovascular bundle cut lengthwise (fat, nerve, artery above, vein below)
    yc = YY + 1.72
    fasc = 0.5 + 0.5 * np.sin((yc + 0.003 * noise) / 0.009)
    nerve = COL["nerve"] * (0.96 + 0.04 * fasc[..., None])
    cn = mix(COL["canalFat"] * (1 + 0.04 * noise[..., None]), nerve, sst(0.05, 0.03, np.abs(yc + 0.005)))
    tube = lambda c0, r: np.sqrt(np.clip(1 - ((yc - c0) / r) ** 2, 0, 1))  # cylinder shading
    cn = cn * (0.85 + 0.15 * tube(-0.005, 0.05)[..., None])
    cn = mix(cn, COL["artery"] * (0.75 + 0.45 * tube(0.06, 0.014))[..., None], 0.55 * sst(0.014, 0.008, np.abs(yc - 0.06)))
    cn = mix(cn, COL["vein"] * (0.75 + 0.45 * tube(-0.064, 0.018))[..., None], 0.5 * sst(0.018, 0.011, np.abs(yc + 0.064)))
    cn = mix(cn, COL["laminaDura"], sst(0.088, 0.098, np.abs(yc)))
    in_canal = canal & outline
    col = np.where(in_canal[..., None], cn, col)
    # premolar crypts filled by the dental follicle; the 6's crypt only lined
    fol = (crypt_g & ~germ_in) | (c6 & outline)
    fcol = mix(COL["follicle"] * 0.9, COL["follicle"] * 1.05, sst(0.0, 0.06, nd.distance_transform_edt(holes) * STEP)) * (1 + 0.05 * noise[..., None])
    col = np.where((fol & ~tooth_in)[..., None], fcol, col)
    solid = bone | pdl | in_canal | (fol & ~tooth_in)
    return col, solid


TOP = {"C": 0.60, "D": 0.55, "E": 0.52}
CH = {"C": 6.0 / 11, "D": 6.0 / 11, "E": 5.5 / 11}
W = {"C": 0.46, "D": 0.70, "E": 0.90}


def papillae():
    m = np.zeros(SS.shape, bool)
    ids = ["C", "D", "E"]
    for a, b in zip(ids, ids[1:]):
        sc = (PLACES[a]["s"] + W[a] / 2 + PLACES[b]["s"] - W[b] / 2) / 2
        tip = min(TOP[a] - CH[a], TOP[b] - CH[b]) + 0.2  # just below the contact area
        prof = tip - 0.9 * ((SS - sc) / 0.16) ** 2
        m |= (YY < prof) & (np.abs(SS - sc) < 0.2)
    # mesial of C and the free gingiva around each tooth's neck
    for t in ids:
        cej = TOP[t] - CH[t]
        m |= (np.abs(SS - PLACES[t]["s"]) < W[t] / 2 + 0.06) & (YY < cej + 0.06)
    return m & (YY > -0.2)


def gum_layers():
    g = (gum | papillae()) & ~tooth_in & ~(outline & ~crypt6(1) & (YY < -0.16))
    air = ~(g | tooth_in | outline)
    d_air = nd.distance_transform_edt(~air) * STEP
    c = mix(COL["gumCT"], COL["epith"], sst(0.045, 0.025, d_air))
    vn = nd.gaussian_filter(rng.random(g.shape), 1.5)
    vessels = sst(2.2, 2.8, (vn - vn.mean()) / vn.std())  # sparse capillary loops
    c = mix(c, COL["gumVessel"], vessels * sst(0.03, 0.06, d_air) * 0.25)
    c = c * (1 + 0.03 * noise[..., None])
    return c, g


def sheet(name, col, solid):
    Xf, Yf, Zf = at_d(EPS)
    P = to_b(Xf, Yf, Zf)
    keep = nd.binary_dilation(solid) & ~(tooth_in | germ_in)
    keep &= solid | nd.binary_dilation(solid)
    id_ = -np.ones(solid.shape, int)
    id_[keep] = np.arange(keep.sum())
    faces = []
    nv, nu = solid.shape
    a = id_[:-1, :-1]
    b = id_[:-1, 1:]
    c_ = id_[1:, 1:]
    d = id_[1:, :-1]
    anys = solid[:-1, :-1] | solid[:-1, 1:] | solid[1:, 1:] | solid[1:, :-1]
    ok = (a >= 0) & (b >= 0) & (c_ >= 0) & (d >= 0) & anys
    F = np.concatenate([np.stack([a[ok], b[ok], c_[ok]], 1), np.stack([a[ok], c_[ok], d[ok]], 1)])
    # edge vertices take their solid neighbour's colour
    colf = col.copy()
    for _ in range(2):
        grow = nd.grey_dilation(colf, size=(3, 3, 1))
        colf = np.where(solid[..., None], colf, grow)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P[keep].tolist(), [], F.tolist())
    me.update()
    at = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
    cc = np.clip(colf[keep], 0, 1)
    at.data.foreach_set("color", np.concatenate([cc, np.ones((len(cc), 1))], 1).ravel().astype(np.float32))
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.ply_export(filepath=os.path.join(MESH, name + ".ply"), export_selected_objects=True, ascii_format=False,
                          export_normals=False, export_uv=False, export_colors="SRGB", apply_modifiers=False)
    bpy.data.objects.remove(o)
    print("wrote", name, int(keep.sum()), "verts", flush=True)


for op in (0, 1):
    col, solid = build(op)
    sheet(f"bonecap_{op}", col, solid)
gc, gs = gum_layers()
sheet("gumcap", gc, gs)
