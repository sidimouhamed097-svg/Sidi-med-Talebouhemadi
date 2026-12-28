"""
Ep06 · the anatomical context around the teeth (run after prep_ep06.py, same output folder).

  skull.ply      licensed skull ("Human Male Skull", ruslangadzhiev, CC BY 4.0), fitted to the
                 dentition (orbits / incisors / occlusal plane); its own teeth are removed, because the
                 licensed Dundee teeth replace them
  head.ply       licensed head ("Male Head Base mesh", DEGUIDER, CC BY 4.0), a neutral, generic sculpt
                 (not a real person), fitted to the skull (eyes in the orbits, chin over the menton)
  gum.ply        gingiva of both arches: attached gingiva and alveolar mucosa (vertex colour), scalloped
                 margin and interdental papillae, carved around the real teeth
  bone.ply       alveolar bone of both arches (crest ≈ 1.5–2 mm apical to the CEJ, thin periodontal
                 ligament space around every root)
  sec_*.ply      mesiodistal sections through the left first molars (one plane per arch, the lingual half
                 kept): every mesh clipped, plus one vertex-coloured histology sheet on the cut face
                 (enamel, dentin, pulp — inflamed in 26 —, the root filling and core of 36, periodontal
                 ligament, cortical and trabecular bone, maxillary sinus floor, inferior alveolar canal
                 with nerve, artery and vein, gingival epithelium and connective tissue)

Usage: python scripts/ep06/prep_context.py <dundeeDir> <skull.glb> <head.glb> <meshDir>
"""
import glob
import json
import math
import os
import sys

import bpy  # noqa: I001
import bmesh
import numpy as np
import scipy.ndimage as nd
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree

DUN, SKULL, HEAD, M = sys.argv[1:5]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio3d", "blender"))
import teeth  # noqa: E402
import voxel  # noqa: E402

teeth.CFG.update(out=M)
A = json.load(open(os.path.join(M, "anchors.json")))


def lin(h):
    return teeth.lin(h)


def load_ply(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.ply_import(filepath=os.path.join(M, name + ".ply"))
    o = bpy.context.selected_objects[0]
    P = np.array([v.co[:] for v in o.data.vertices])
    F = np.array([[i for i in p.vertices] for p in o.data.polygons])
    C = None
    if "Col" in o.data.color_attributes:
        a = o.data.color_attributes["Col"]
        c = np.zeros(len(a.data) * 4, np.float32)
        a.data.foreach_get("color", c)
        C = c.reshape(-1, 4)[:, :3]
    return P, F, C


def import_glb(fn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=fn)
    parts = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        parts.append((o.name, np.array([v.co[:] for v in bm.verts]), np.array([[v.index for v in f.verts] for f in bm.faces])))
        bm.free()
    return parts


# ------------------------------------------------------------------ the teeth (world frame)
TEETH = {}
for f in sorted(glob.glob(os.path.join(M, "tooth_*.ply"))):
    k = int(os.path.basename(f)[6:-4])
    TEETH[k] = load_ply(f"tooth_{k}")[:2]
TEETH[26] = load_ply("hero26")[:2]
TEETH[36] = load_ply("hero36")[:2]
ALLP = np.concatenate([p for p, f in TEETH.values()])
OCC = A["occz"]


def upper(k):
    return k < 30


def cej_z(P, up):
    """CEJ height: ≈ 40 % of the tooth length from the occlusal end"""
    lo, hi = P[:, 2].min(), P[:, 2].max()
    return lo + 0.4 * (hi - lo) if up else hi - 0.4 * (hi - lo)


# ------------------------------------------------------------------ skull + head fit
# skull (cm, facing -y, z up) → world: arch half-width 2.8 cm ↔ the dentition's; incisors and occlusal
# plane on the dentition's (see the episode notes)
SK_S = 1.19
mid_x = (TEETH[11][0][:, 0].max() + TEETH[21][0][:, 0].min()) / 2
SK_T = np.array([mid_x, ALLP[:, 1].min() + 7.6 * SK_S, OCC + 3.3 * SK_S])


def sk2w(P):
    return P * SK_S + SK_T


skull = import_glb(SKULL)
SP = np.concatenate([p for _, p, f in skull])
off = np.cumsum([0] + [len(p) for _, p, f in skull[:-1]])
SF = np.concatenate([f + o for (_, p, f), o in zip(skull, off)])
SP = sk2w(SP)
# remove the skull's own teeth: faces near the dental arch at crown level, or near our teeth
tree = cKDTree(ALLP[::3])
d, _ = tree.query(SP)
crown_band = np.abs(SP[:, 2] - OCC) < 0.95
drop_v = (d < 0.32) | (crown_band & (d < 0.75))
keep_f = ~drop_v[SF].any(1)
SF = SF[keep_f]
used = np.unique(SF)
remap = -np.ones(len(SP), int)
remap[used] = np.arange(len(used))
SP, SF = SP[used], remap[SF]
teeth.write("skull", SP, SF.tolist(), np.tile(lin("#e9dcc2"), (len(SP), 1)))

# head (generic base mesh): eyes 0.19 apart ↔ orbit centres (±2.6 cm); eye → chin 0.352 ↔ orbit → menton + soft tissue
head = import_glb(HEAD)
HP = np.concatenate([h[1] for h in head])  # face + eyeballs (sculpture: one material)
_off = np.cumsum([0] + [len(h[1]) for h in head[:-1]])
HF = np.concatenate([h[2] + o for h, o in zip(head, _off)])
sx, sz = 5.2 / 0.19, 11.4 / 0.352
sy = (sx + sz) / 2
Hc = np.array([0.0, 0.168, 0.607])
Hs = np.c_[(HP[:, 0] - Hc[0]) * sx, -5.25 + (HP[:, 1] - Hc[1]) * sy, 3.47 + (HP[:, 2] - Hc[2]) * sz]
HW = sk2w(Hs)
teeth.write("head", HW, HF.tolist(), None)
print("head bbox", HW.min(0).round(2), HW.max(0).round(2), "skull bbox", SP.min(0).round(2), SP.max(0).round(2))

# ------------------------------------------------------------------ gum + alveolar bone (SDF)
STEP = 0.035
lo = ALLP.min(0) - np.array([0.6, 0.6, 1.4])
hi = ALLP.max(0) + np.array([0.6, 0.9, 1.4])
shape = tuple(np.ceil((hi - lo) / STEP).astype(int) + 1)
print("grid", shape)
Pall, Fall = [], []
o_ = 0
for k, (p, f) in TEETH.items():
    Pall.append(p)
    Fall.append(f + o_)
    o_ += len(p)
Pall, Fall = np.concatenate(Pall), np.concatenate(Fall)
inside = voxel.majority_voxelize(Pall, Fall, lo, STEP, shape)
inside = nd.binary_closing(inside, iterations=1)
tsdf = np.where(inside, -nd.distance_transform_edt(inside), nd.distance_transform_edt(~inside)).astype(np.float32) * STEP
G = voxel.grid_points(lo, STEP, shape)
gx, gy, gz = G


def quad_params(ids, up):
    """per-tooth centre (x, y) at the CEJ, CEJ z, apex z, half bucco-lingual width, ordered mesial → distal"""
    rows = []
    for k in ids:
        P = TEETH[k][0]
        cz = cej_z(P, up)
        band = P[np.abs(P[:, 2] - cz) < 0.12]
        c = band[:, :2].mean(0)
        apex = P[:, 2].max() if up else P[:, 2].min()
        rows.append([c[0], c[1], cz, apex])
    rows = np.array(rows)
    # half width: extent perpendicular to the arch direction
    out = []
    for i, k in enumerate(ids):
        a = rows[max(i - 1, 0), :2]
        b = rows[min(i + 1, len(ids) - 1), :2]
        t = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        n = np.array([-t[1], t[0]])
        P = TEETH[k][0]
        band = P[np.abs(P[:, 2] - rows[i, 2]) < 0.12][:, :2] - rows[i, :2]
        hw = 0.5 * np.ptp(band @ n)
        out.append(list(rows[i]) + [hw])
    return np.array(out)


def dense(rows, ext0=0.0, ext1=0.45, n=900):
    """densely sampled arch curve with interpolated parameters; papilla factor at the contacts"""
    c = rows[:, :2]
    # extend distally (tuberosity / retromolar region) and mesially to the midline
    d1 = c[-1] - c[-2]
    c_ext = np.vstack([c, c[-1] + d1 / np.linalg.norm(d1) * ext1])
    r_ext = np.vstack([rows, rows[-1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c_ext, axis=0), axis=1))]
    ss = np.linspace(-0.25, s[-1], n)
    X = np.interp(ss, s, c_ext[:, 0], left=None)
    Y = np.interp(ss, s, c_ext[:, 1])
    # extrapolate mesially along the first segment
    d0 = (c_ext[1] - c_ext[0]) / np.linalg.norm(c_ext[1] - c_ext[0])
    neg = ss < 0
    X[neg] = c_ext[0, 0] + d0[0] * ss[neg]
    Y[neg] = c_ext[0, 1] + d0[1] * ss[neg]
    par = np.stack([np.interp(ss, s, r_ext[:, j]) for j in (2, 3, 4)], 1)
    contacts = (s[:-2] + s[1:-1]) / 2
    contacts = contacts[1:] if len(contacts) > 1 else contacts
    pap = np.zeros_like(ss)
    for sc in list((s[:-2] + s[1:-1]) / 2):
        pap = np.maximum(pap, np.exp(-((ss - sc) / 0.17) ** 2))
    pap = np.maximum(pap, np.exp(-((ss - (-0.0)) / 0.17) ** 2) * 0.9)  # midline papilla
    return np.c_[X, Y], par, pap


def smin(a, b, k=0.1):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k=0.06):
    h = np.clip(0.5 - 0.5 * (b - a) / k, 0, 1)
    return a * h + b * (1 - h) + k * h * (1 - h)


GUM = np.full(shape, 9.0, np.float32)
BONE = np.full(shape, 9.0, np.float32)
MUC = np.zeros(shape, np.float32)  # 0 attached gingiva … 1 alveolar mucosa
for ids, up in (([11, 12, 13, 14, 15, 16, 17, 18], True), ([21, 22, 23, 24, 25, 26, 27, 28], True),
                ([31, 32, 33, 34, 35, 36, 37, 38], False), ([41, 42, 43, 44, 45, 46, 47, 48], False)):
    rows = quad_params(ids, up)
    C2, par, pap = dense(rows)
    kd = cKDTree(C2)
    pts = np.c_[gx.ravel(), gy.ravel()]
    dh, ii = kd.query(pts)
    dh = dh.reshape(shape)
    ii = ii.reshape(shape)
    cz, az, hw = par[ii, 0], par[ii, 1], par[ii, 2]
    pp = pap[ii]
    sgn = 1.0 if up else -1.0  # +1: the apex is up
    zz = gz * sgn
    crest = (cz + sgn * 0.17) * sgn - 0.09 * pp
    top = (az + sgn * (0.75 if up else 1.4)) * sgn
    margin = (cz + sgn * 0.03) * sgn - 0.27 * pp
    gtop = top + 0.05  # the mucosa covers the whole root length
    # the alveolar process hugs the roots (juga): inflated teeth, smoothly united with a core that
    # stays inside the root envelope; the gingiva is a 1–3 mm cuff over it
    core_b = dh - (hw - 0.12)
    core_g = dh - (hw - 0.1)
    bone = smax(smax(smin(tsdf - 0.11, core_b, 0.14), crest - zz, 0.05), zz - top, 0.25)
    gum = smax(smax(smin(tsdf - (0.07 + 0.07 * np.clip((zz - margin) / 0.35, 0, 1)), core_g, 0.1), margin - zz, 0.03), zz - gtop, 0.3)
    BONE = np.minimum(BONE, bone)
    GUM = np.minimum(GUM, gum)
    mg = np.clip((zz - (margin + 0.48 + 0.05 * np.sin(gx * 9 + gy * 5))) / 0.1, 0, 1)
    MUC = np.where(gum < 0.05, np.maximum(MUC, mg), MUC)
GUM = np.maximum(GUM, -tsdf + 0.004)
BONE = np.maximum(BONE, -(tsdf - 0.028))
GUM = nd.gaussian_filter(GUM, 0.7)
BONE = nd.gaussian_filter(BONE, 0.7)


def gum_col(V):
    mu = voxel.sample(nd.gaussian_filter(MUC, 1.5), lo, STEP, V)
    att, mucosa = lin("#f2b0a6"), lin("#d97f7c")
    return att[None] * (1 - mu[:, None]) + mucosa[None] * mu[:, None]


def split_write(name, me):
    """write <name>_u / <name>_l: faces above / below the occlusal plane (the arches never touch)"""
    V = np.array([v.co[:] for v in me.vertices])
    Fs = [list(p.vertices) for p in me.polygons]
    C = None
    if "Col" in me.color_attributes:
        a = me.color_attributes["Col"]
        c = np.zeros(len(a.data) * 4, np.float32)
        a.data.foreach_get("color", c)
        C = c.reshape(-1, 4)[:, :3]
    cz = np.array([V[f, 2].mean() for f in Fs])
    for suf, sel in (("_u", cz > OCC), ("_l", cz <= OCC)):
        F = [f for f, k in zip(Fs, sel) if k]
        if not F:
            continue
        used = np.unique(np.concatenate([np.array(f) for f in F]))
        remap = -np.ones(len(V), int)
        remap[used] = np.arange(len(used))
        m2 = bpy.data.meshes.new(name + suf)
        m2.from_pydata(V[used].tolist(), [], [remap[np.array(f)].tolist() for f in F])
        m2.update()
        for p in m2.polygons:
            p.use_smooth = True
        if C is not None:
            a = m2.color_attributes.new("Col", "BYTE_COLOR", "POINT")
            a.data.foreach_set("color", np.concatenate([C[used], np.ones((len(used), 1))], 1).ravel().astype(np.float32))
        write_me(name + suf, m2)


def write_me(name, me):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.wm.ply_export(filepath=os.path.join(M, name + ".ply"), export_selected_objects=True, ascii_format=False,
                          export_normals=False, export_uv=False, export_colors="SRGB", apply_modifiers=False)
    print("wrote", name, len(me.vertices), "verts", flush=True)
    return o


bpy.ops.wm.read_factory_settings(use_empty=True)
me_g = voxel.sdf_mesh("gum", GUM, lo, STEP, gum_col)
split_write("gum", me_g)
me_b = voxel.sdf_mesh("bone", BONE, lo, STEP, lambda V: np.tile(lin("#e6d6b8"), (len(V), 1)))
split_write("bone", me_b)


# ------------------------------------------------------------------ sections through the left first molars
# one mesiodistal plane per arch (through the pulp of 26, through the canals of 36); lingual half kept
X0U = float(np.mean(load_ply("pulp26")[0][:, 0]))
X0L = float(np.median(load_ply("gp36")[0][:, 0]))


def clip_write(name, P, F, C, x0):
    """bisect at x = x0 and keep x ≤ x0; writes sec_<name>.ply"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(), [], F.tolist())
    me.update()
    if C is not None:
        a = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([C, np.ones((len(C), 1))], 1).ravel().astype(np.float32))
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x0, 0, 0), plane_no=(1, 0, 0), clear_outer=True)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if len(me.vertices):
        write_me("sec_" + name, me)


SKIP = []
for k, (p, f) in TEETH.items():
    x0 = X0U if upper(k) else X0L
    if p[:, 0].min() > x0:
        SKIP.append(int(k))
    elif p[:, 0].max() > x0 - 0.02:
        _, _, c = load_ply(f"tooth_{k}" if k not in (26, 36) else f"hero{k}")
        clip_write(f"tooth_{k}", p, f, c, x0)
P26p, F26p, _ = load_ply("pulp26")
clip_write("pulp26", P26p, F26p, np.tile(lin("#b8202c"), (len(P26p), 1)), X0U)
PG, FG, CG = load_ply("gp36")
clip_write("gp36", PG, FG, CG, X0L)
for nm, vol, colfn in (("gum", GUM, gum_col), ("bone", BONE, lambda V: np.tile(lin("#e6d6b8"), (len(V), 1)))):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = voxel.sdf_mesh(nm, vol, lo, STEP, None)
    V = np.array([v.co[:] for v in me.vertices])
    F = np.array([list(p.vertices) for p in me.polygons])
    cz = V[F].mean(1)[:, 2]
    for suf, sel, x0 in (("_u", cz > OCC, X0U), ("_l", cz <= OCC, X0L)):
        Fs = F[sel]
        used = np.unique(Fs)
        remap = -np.ones(len(V), int)
        remap[used] = np.arange(len(used))
        clip_write(nm + suf, V[used], remap[Fs], colfn(V[used]), x0)


def inside_mesh(P, F, pts):
    """parity of +x rays (each point on the plane)"""
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    res = np.zeros(len(pts), bool)
    d = Vector((1, 0, 0))
    bb0, bb1 = P.min(0) - 0.01, P.max(0) + 0.01
    sel = np.where((pts[:, 1] > bb0[1]) & (pts[:, 1] < bb1[1]) & (pts[:, 2] > bb0[2]) & (pts[:, 2] < bb1[2]) & (pts[:, 0] > bb0[0]) & (pts[:, 0] < bb1[0]))[0]
    for i in sel:
        o = Vector(pts[i])
        n = 0
        for _ in range(32):
            loc, nrm, idx, dist = bvh.ray_cast(o, d)
            if loc is None:
                break
            n += 1
            o = loc + d * 1e-5
        res[i] = n % 2 == 1
    return res


def surf_dist(P, F, pts, mask):
    bvh = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(f) for f in F])
    out = np.full(len(pts), 9.0)
    for i in np.where(mask)[0]:
        loc, nrm, idx, dist = bvh.find_nearest(Vector(pts[i]))
        out[i] = dist
    return out


def band(shape, s1, s2, rng):
    r = rng.standard_normal(shape)
    f = nd.gaussian_filter(r, s1) - nd.gaussian_filter(r, s2)
    return (f / f.std()).ravel()


ENAMEL, ENAMEL_DEJ = lin("#f6f3ec"), lin("#dcd8cf")
DENT_O, DENT_I = lin("#ecd3a4"), lin("#d9b27a")
PULP_N, PULP_INF, PULP_HOT = lin("#d99393"), lin("#a50f1d"), lin("#ff4b3a")
GP, CORE = lin("#e07a46"), lin("#dfe7ec")


def section(x0, is_up, tag):
    SH = 0.006
    ys = np.arange(-1.75, 1.95, SH)
    zs = np.arange(OCC - 0.02, 2.65, SH) if is_up else np.arange(-2.75, OCC + 0.02, SH)
    YY, ZZ = np.meshgrid(ys, zs, indexing="ij")
    Q = np.c_[np.full(YY.size, x0 + 0.002), YY.ravel(), ZZ.ravel()]
    N = len(Q)
    col = np.zeros((N, 3))
    filled = np.zeros(N, bool)
    rng = np.random.default_rng(6 if is_up else 7)
    grain = nd.gaussian_filter(rng.standard_normal(YY.shape), 1.2).ravel()
    grain = grain / np.abs(grain).max()
    for k, (p, f) in TEETH.items():
        if upper(k) != is_up or p[:, 0].max() < x0 or p[:, 0].min() > x0:
            continue
        ins = inside_mesh(p, f, Q)
        if not ins.any():
            continue
        dist = surf_dist(p, f, Q, ins)
        cz = cej_z(p, is_up)
        crown = (Q[:, 2] < cz) if is_up else (Q[:, 2] > cz)
        occ_end = p[:, 2].min() if is_up else p[:, 2].max()
        tcej = np.clip(np.abs(Q[:, 2] - cz) / max(abs(occ_end - cz), 1e-3), 0, 1)
        e_th = 0.025 + 0.19 * tcej
        enam = (dist < e_th) & crown
        ke = np.clip(dist / np.maximum(e_th, 1e-3), 0, 1)[:, None]
        c_en = ENAMEL[None] * (1 - ke) + ENAMEL_DEJ[None] * ke
        # dentin: lighter mantle dentin under the enamel, deeper colour toward the pulp, fine tubule grain
        kd = np.clip((dist - e_th * crown) / 0.25, 0, 1)[:, None]
        c_de = (DENT_O[None] * (1 - kd) + DENT_I[None] * kd) * (1 + 0.04 * grain[:, None])
        c = np.where(enam[:, None], c_en, c_de)
        if k == 26:
            pin = inside_mesh(P26p, F26p, Q) & ins
            dp = surf_dist(P26p, F26p, Q, pin)
            inf = np.clip(dp / 0.05, 0, 1)[:, None]
            c = np.where(pin[:, None], PULP_INF[None] * (0.7 + 0.3 * inf) + PULP_HOT[None] * 0.35 * (1 - inf), c)
            # odontoblast layer: a thin pale line lining the pulp
            near = ins & ~pin & (surf_dist(P26p, F26p, Q, ins & ~pin & (dist > 0.02)) < 0.012)
            c = np.where(near[:, None], lin("#f0d9c8")[None], c)
        elif k == 36:
            gin = inside_mesh(PG, FG, Q) & ins
            c36 = np.array([A["c36"][0], -A["c36"][2], A["c36"][1]])
            dy = Q[:, 1] - c36[1]
            chamber = ((dy / 0.3) ** 2 + ((Q[:, 2] - (cz + 0.06)) / 0.15) ** 2 < 1)
            access = (np.abs(dy) < 0.16 + 0.05 * np.clip((Q[:, 2] - cz) / 0.6, 0, 1)) & (Q[:, 2] > cz)
            core = (chamber | access) & ins & (dist > 0.025)
            c = np.where(core[:, None], CORE[None] * (1 + 0.02 * grain[:, None]), c)
            c = np.where(gin[:, None], GP[None] * (1 + 0.04 * grain[:, None]), c)
        else:
            pul = (dist > 0.24) & ins
            c = np.where(pul[:, None], PULP_N[None], c)
        col = np.where(ins[:, None], c, col)
        filled |= ins
    tooth_mask = filled.copy()
    g = voxel.sample(GUM, lo, STEP, Q)
    b = voxel.sample(BONE, lo, STEP, Q)
    t = voxel.sample(tsdf, lo, STEP, Q)
    pdl = (~tooth_mask) & (t < 0.032) & (b > -0.03) & (g < 0)
    bone = (~tooth_mask) & (b < 0) & ~pdl
    gum = (~tooth_mask) & (g < 0) & ~bone & ~pdl
    # trabecular bone: a network of thin trabeculae (ridges of a band-passed field), marrow between
    f1 = band(YY.shape, 2.2, 7.0, rng)
    tr_mask = np.abs(f1) < 0.42
    cort = bone & ((b > -0.06) | (t < 0.055))
    trab = bone & ~cort
    marrow = lin("#c47a5c")[None] * (0.85 + 0.15 * band(YY.shape, 5, 15, rng)[:, None].clip(-1, 1))
    bc = np.where(tr_mask[:, None], lin("#eedfc2")[None] * (0.96 + 0.04 * grain[:, None]), marrow)
    col = np.where(trab[:, None], bc, col)
    # cortical bone with faint lamellae
    lam = 0.97 + 0.03 * np.sin(b * 900.0)
    col = np.where(cort[:, None], lin("#f3e9d4")[None] * lam[:, None], col)
    col = np.where(pdl[:, None], lin("#cf7b78")[None] * (0.95 + 0.05 * grain[:, None]), col)
    epi = gum & (g > -0.028)
    col = np.where((gum & ~epi)[:, None], lin("#d9837e")[None] * (0.96 + 0.04 * grain[:, None]), col)
    col = np.where(epi[:, None], lin("#f2b1a8")[None], col)
    filled |= bone | gum | pdl
    if is_up:
        a26 = A["apex26"]
        sinus_floor = a26[1] + 0.2
        sinus = bone & (Q[:, 2] > sinus_floor) & (np.abs(Q[:, 1] - (-a26[2])) < 1.3)
        col = np.where((sinus & (Q[:, 2] < sinus_floor + 0.05))[:, None], lin("#f3e9d4")[None], col)
        col = np.where((sinus & (Q[:, 2] >= sinus_floor + 0.05))[:, None], lin("#e8b0a4")[None], col)  # sinus lining
        filled &= ~(sinus & (Q[:, 2] > sinus_floor + 0.09))
    else:
        p3 = np.array(A["path_v3"])
        cy, cz_ = -p3[:, 2], p3[:, 1]
        o = np.argsort(cy)
        can_z = np.interp(Q[:, 1], cy[o], cz_[o])
        dz = Q[:, 2] - can_z
        canal = bone & (np.abs(dz) < 0.16)
        col = np.where((canal & (np.abs(dz) > 0.13))[:, None], lin("#f6eedc")[None], col)
        inner = canal & (np.abs(dz) <= 0.13)
        fasc = 0.9 + 0.1 * np.sin(dz * 160)
        col = np.where(inner[:, None], lin("#ecc766")[None] * fasc[:, None], col)
        col = np.where((inner & (dz > 0.065))[:, None], lin("#b8323a")[None], col)
        col = np.where((inner & (dz < -0.075))[:, None], lin("#4d5d9e")[None], col)
    # soften the colour boundaries (anti-aliasing of the histology)
    img = col.reshape(YY.shape + (3,))
    img = np.stack([nd.gaussian_filter(img[..., i], 0.6) for i in range(3)], -1)
    col = img.reshape(-1, 3)
    ny, nz = YY.shape
    idx = np.arange(N).reshape(ny, nz)
    fm = filled.reshape(ny, nz)
    ok = fm[:-1, :-1] & fm[1:, :-1] & fm[1:, 1:] & fm[:-1, 1:]
    faces = np.stack([idx[:-1, :-1][ok], idx[1:, :-1][ok], idx[1:, 1:][ok], idx[:-1, 1:][ok]], 1)
    used = np.unique(faces)
    remap = -np.ones(N, int)
    remap[used] = np.arange(len(used))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("sheet")
    me.from_pydata(Q[used].tolist(), [], remap[faces].tolist())
    me.update()
    at = me.color_attributes.new("Col", "BYTE_COLOR", "POINT")
    at.data.foreach_set("color", np.concatenate([np.clip(col[used], 0, 1), np.ones((len(used), 1))], 1).ravel().astype(np.float32))
    write_me("sec_sheet_" + tag, me)


section(X0U, True, "u")
section(X0L, False, "l")

A.update({"x0u": X0U, "x0l": X0L, "sec_skip": SKIP, "head_nose": [float(HW[:, 0].mean()), float(HW[:, 2].mean()), float(-HW[:, 1].min())]})
# skin points over the first molars (for the HUD rings on the face) and the nose tip
_HP = load_ply("head")[0]


def _three(q):
    return [round(float(q[0]), 3), round(float(q[2]), 3), round(float(-q[1]), 3)]


for k in ("c36", "c26"):
    b = np.array([A[k][0], -A[k][2], A[k][1]])
    sel = _HP[(np.abs(_HP[:, 1] - b[1]) < 0.6) & (np.abs(_HP[:, 2] - b[2]) < 0.6)]
    A["cheek" + k[1:]] = _three(sel[sel[:, 0].argmax()])
A["nose"] = _three(_HP[_HP[:, 1].argmin()])
json.dump(A, open(os.path.join(M, "anchors.json"), "w"), indent=1)
print("done")
