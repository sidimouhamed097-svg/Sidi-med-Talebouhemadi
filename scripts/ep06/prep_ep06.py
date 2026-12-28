"""
Ep06 · prepare the licensed anatomy for «الألم المُحال» (referred dental pain).

Sources (University of Dundee, School of Dentistry, Sketchfab @DundeeDental, all CC BY 4.0):
  perm_dentition.glb  "Permanent Dentition": all 32 permanent teeth in occlusion (the arch layout)
  u26_mb2.glb         maxillary first molar with its pulp (crown, roots and pulp are separate meshes)
  t36.glb             mandibular first molar
The two hero molars (26 = the real source of the pain, 36 = the tooth the patient feels) replace their
low-poly counterparts in the arch: each is fitted onto it with a scaled rigid ICP.

Everything is written in ONE world frame (Blender: +Z up, +X the patient's left, -Y anterior),
1 unit = 11 mm, origin between the two hero molars. Outputs (PLY + anchors.json):
  tooth_<fdi>.ply   arch teeth (subdivided, vertex-coloured enamel / cervical / root)
  hero26.ply, pulp26.ply      upper-left first molar and its pulp
  hero36.ply, gp36.ply        lower-left first molar and its root-canal filling (gutta-percha path)
  nerve_v2.ply, nerve_v3.ply, nerve_root.ply   maxillary / mandibular / central trigeminal pathway
                    (tubes; vertex colour R = position along the pathway, for travelling signals)
  anchors.json      key points in three.js space (x, y up, z toward the viewer) for the HUD pins

Usage: python scripts/ep06/prep_ep06.py <glbDir> <outDir>
"""
import json
import math
import os
import sys

import bpy  # noqa: I001
import bmesh
import numpy as np
from scipy.spatial import cKDTree

GLB, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio3d", "blender"))
import teeth  # noqa: E402

teeth.CFG.update(glb=GLB, out=OUT)

# ------------------------------------------------------------------ the arch (mesh name → FDI)
NAME2FDI = {
    "LL1seam_2": 31, "LL2seam_2": 32, "LL3seam_2": 33, "LL4seam_2": 34, "LL5seam_3": 35, "LL6seam_2": 36, "LL7seam_2": 37, "LL8seam_2": 38,
    "ZBrushPolyMesh3D7_Mandible_ll1": 41, "ZBrushPolyMesh3D6_Mandible_l2": 42, "ZBrushPolyMesh3D5_Mandible_ll3": 43, "ZBrushPolyMesh3D3_Mandible_ll4": 44,
    "ZBrushPolyMesh3D4_Mandible_ll5": 45, "ZBrushPolyMesh3D2_Mandible_blinn10": 46, "ZBrushPolyMesh3D1_Mandible_ll7": 47, "ZBrushPolyMesh3D_Mandible_ll8": 48,
    "polySurface1_UL1": 21, "ZBrushPolyMesh3D1_blinn14": 22, "ZBrushPolyMesh3D2_blinn15": 23, "ZBrushPolyMesh3D3_blinn16": 24,
    "ZBrushPolyMesh3D4_blinn17": 25, "ZBrushPolyMesh3D5_blinn18": 26, "polySurface9_blinn19": 27, "ZBrushPolyMesh3D7_blinn20": 28,
    "polySurface2_UL1": 11, "polySurface4_blinn14": 12, "polySurface6_blinn15": 13, "ZBrushPolyMesh3D8_blinn16": 14,
    "ZBrushPolyMesh3D9_blinn17": 15, "polySurface8_blinn18": 16, "polySurface10_blinn19": 17, "polySurface12_blinn20": 18,
}


def fdi_of(name):
    for k, v in NAME2FDI.items():
        if name.startswith(k):
            return v
    return None


def import_glb(fn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, fn))
    out = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or len(o.data.vertices) < 50:
            continue
        me = o.data.copy()
        me.transform(o.matrix_world)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        P = np.array([v.co[:] for v in bm.verts])
        F = np.array([[v.index for v in f.verts] for f in bm.faces])
        bm.free()
        out[o.name] = (P, F)
    return out


def subdivide(P, F, levels=2):
    """Catmull-Clark smoothing of the low-poly arch teeth"""
    me = bpy.data.meshes.new("s")
    me.from_pydata(P.tolist(), [], F.tolist())
    o = bpy.data.objects.new("s", me)
    bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("ss", "SUBSURF")
    m.levels = levels
    m.render_levels = levels
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me2 = bpy.data.meshes.new_from_object(ev)
    bm = bmesh.new()
    bm.from_mesh(me2)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    P2 = np.array([v.co[:] for v in bm.verts])
    F2 = np.array([[v.index for v in f.verts] for f in bm.faces])
    bm.free()
    bpy.data.objects.remove(o)
    return P2, F2


arch = import_glb("perm_dentition.glb")
T = {}
for name, (P, F) in arch.items():
    f = fdi_of(name)
    if f:
        T[f] = (P, F)
assert len(T) == 32, sorted(T)


def md_extent(P):
    """mesiodistal crown extent of a molar: the major horizontal axis of its crown"""
    z = P[:, 2]
    up = abs(z.max() - 1.17) > abs(z.min() - 1.17)  # upper teeth hang down from the occlusal plane
    crown = P[(z < z.min() + 0.35 * (z.max() - z.min()))] if up else P[(z > z.max() - 0.35 * (z.max() - z.min()))]
    h = crown[:, :2] - crown[:, :2].mean(0)
    w, ev = np.linalg.eigh(np.cov(h.T))
    a = h @ ev[:, -1]
    return a.max() - a.min()


S = 1.0 / md_extent(T[36][0])  # 36 crown ≈ 11 mm = 1 unit
ORIGIN = (T[26][0].mean(0) + T[36][0].mean(0)) / 2
OCC_Z = None


def to_world(P):
    return (P - ORIGIN) * S


for f in T:
    T[f] = (to_world(T[f][0]), T[f][1])
OCC_Z = float(np.mean([T[26][0][:, 2].min(), T[36][0][:, 2].max()]))
print("scale", S, "occlusal plane z", OCC_Z)


def is_upper(f):
    return f < 30


def axis_h(P, upper):
    """normalised height along the tooth: 0 apex … 1 crown tip (occlusal/incisal)"""
    c = P.mean(0)
    X = P - c
    w, ev = np.linalg.eigh(np.cov(X.T))
    ax = ev[:, -1]
    if (ax[2] > 0) == upper:  # point the axis toward the crown
        ax = -ax
    h = X @ ax
    return (h - h.min()) / (h.max() - h.min()), ax


def colours(P, upper, cej=0.64):
    h, _ = axis_h(P, upper)
    return teeth.tooth_colors(np.c_[P[:, :2], h], cej, True, 1.0)


# ------------------------------------------------------------------ hero molars: scaled rigid ICP
def kabsch(A, B, scale=True):
    ca, cb = A.mean(0), B.mean(0)
    A0, B0 = A - ca, B - cb
    U, s, Vt = np.linalg.svd(A0.T @ B0)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1, 1, d])
    R = Vt.T @ D @ U.T
    k = (s * np.diag(D)).sum() / (A0 ** 2).sum() if scale else 1.0
    return R, k, cb - k * (R @ ca)


def pca_frame(P):
    c = P.mean(0)
    w, ev = np.linalg.eigh(np.cov((P - c).T))
    return c, ev[:, ::-1], np.sqrt(w[::-1])


def fit(src, dst, mirror_options=(False, True)):
    """align src points onto dst (scaled rigid ICP), trying the PCA sign / mirror combinations; returns P → P'"""
    tree = cKDTree(dst)
    cs, Es, ss = pca_frame(src)
    cd, Ed, sd = pca_frame(dst)
    sub = src[np.random.default_rng(1).choice(len(src), min(4000, len(src)), replace=False)]
    best = None
    for mir in mirror_options:
        M = np.diag([-1.0, 1, 1]) if mir else np.eye(3)
        EsM = M @ Es
        for sx in (1, -1):
            for sy in (1, -1):
                sz = sx * sy * np.sign(np.linalg.det(Ed)) * np.sign(np.linalg.det(EsM))
                R0 = Ed @ np.diag([sx, sy, sz]) @ EsM.T
                A = (sub - cs) @ M.T
                cur = (A @ R0.T) * (sd[0] / ss[0]) + cd
                for _ in range(40):
                    d, i = tree.query(cur)
                    keep = d < np.percentile(d, 90)
                    R2, k2, t2 = kabsch(cur[keep], dst[i[keep]])
                    cur = (cur @ R2.T) * k2 + t2
                err = tree.query(cur)[0].mean()
                if best is None or err < best[0]:
                    Rf, kf, tf = kabsch(A, cur)
                    best = (err, mir, M, Rf, kf, tf)
    err, mir, M, Rf, kf, tf = best
    print("fit err", err, "mirror", mir, "scale", kf, flush=True)
    return lambda P: (((P - cs) @ M.T) @ Rf.T) * kf + tf, mir


def joined(parts):
    P = np.concatenate([p for p, f in parts])
    off = np.cumsum([0] + [len(p) for p, f in parts[:-1]])
    F = np.concatenate([f + o for (p, f), o in zip(parts, off)])
    return P, F


def flip_faces_if_mirrored(F, tf):
    o = tf(np.zeros((1, 3)))[0]
    J = tf(np.eye(3)) - o
    return F[:, ::-1] if np.linalg.det(J) < 0 else F


# 26 with pulp
u26 = import_glb("u26_mb2.glb")
parts = sorted(u26.items(), key=lambda kv: -len(kv[1][0]))
tooth26 = parts[0][1]
pulp26 = [v for k, v in parts[1:] if len(v[0]) > 1000][0]
tf26, _ = fit(tooth26[0], T[26][0], (False,))
H26 = (tf26(tooth26[0]), flip_faces_if_mirrored(tooth26[1], tf26))
P26 = (tf26(pulp26[0]), flip_faces_if_mirrored(pulp26[1], tf26))

# 36
t36 = import_glb("t36.glb")
tooth36 = joined(list(t36.values()))
tf36, MIR36 = fit(tooth36[0], T[36][0])
H36 = (tf36(tooth36[0]), flip_faces_if_mirrored(tooth36[1], tf36))


# ------------------------------------------------------------------ the root-canal filling of 36 (gutta-percha)
def root_paths(P, upper=False, n=14):
    """centre lines of the roots: slice below the furcation, cluster each slice into root sections"""
    h, ax = axis_h(P, upper)
    paths = {}
    lv = np.linspace(0.06, 0.6, n)
    for t in lv:
        sl = P[np.abs(h - t) < 0.02]
        if len(sl) < 10:
            continue
        # two roots (mesial / distal) along the arch direction (y)
        y = sl[:, 1]
        cut = (y.min() + y.max()) / 2
        for key, sel in (("m", sl[y < cut]), ("d", sl[y >= cut])):
            if len(sel) > 4:
                paths.setdefault(key, []).append(sel.mean(0))
    return {k: np.array(v) for k, v in paths.items()}


def tube(path, r0, r1, sides=20):
    path = np.asarray(path, float)
    V, Fc, U = [], [], []
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    u = L / L[-1]
    for i, p in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]
        d /= np.linalg.norm(d)
        a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
        nx = np.cross(d, a)
        nx /= np.linalg.norm(nx)
        ny = np.cross(d, nx)
        r = r0 + (r1 - r0) * u[i]
        for k in range(sides):
            th = 2 * math.pi * k / sides
            V.append(p + r * (math.cos(th) * nx + math.sin(th) * ny))
            U.append(u[i])
    for i in range(len(path) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            Fc += [(a, b, b + sides), (a, b + sides, a + sides)]
    c0 = len(V)
    V.append(path[0])
    U.append(0.0)
    c1 = len(V)
    V.append(path[-1])
    U.append(1.0)
    last = (len(path) - 1) * sides
    for k in range(sides):
        Fc.append((c0, (k + 1) % sides, k))
        Fc.append((c1, last + k, last + (k + 1) % sides))
    return np.array(V), np.array(Fc), np.array(U)


def smooth_path(pts, n=60):
    pts = np.asarray(pts, float)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    t /= t[-1]
    ts = np.linspace(0, 1, n)
    out = np.stack([np.interp(ts, t, pts[:, i]) for i in range(3)], 1)
    for _ in range(6):  # gentle Laplacian smoothing, endpoints fixed
        out[1:-1] = 0.25 * out[:-2] + 0.5 * out[1:-1] + 0.25 * out[2:]
    return out


rp = root_paths(H36[0])
gp_parts = []
for k, pth in rp.items():
    pth = pth[np.argsort(pth[:, 2])]  # apex (low) → chamber (high)
    pth[0] += (pth[0] - pth[1]) * 0.0
    V, Fc, U = tube(smooth_path(pth, 40), 0.018, 0.045)
    gp_parts.append((V, Fc))
GP = joined(gp_parts)


# ------------------------------------------------------------------ trigeminal pathways (schematic, anatomically ordered)
def apex(f):
    P = T[f][0]
    return P[np.argmin(P[:, 2])] if not is_upper(f) else P[np.argmax(P[:, 2])]


lower_apices = {f: apex(f) for f in (34, 35, 36, 37, 38)}
upper_apices = {f: apex(f) for f in (24, 25, 26, 27, 28)}
# mandibular canal: below the lower apices, from the mental foramen (≈ 35) back to the ramus,
# up to the mandibular foramen, then the inferior alveolar / mandibular nerve to the ganglion.
lx = np.mean([p[0] for p in lower_apices.values()])
ux = np.mean([p[0] for p in upper_apices.values()])
y8 = lower_apices[38][1]  # +Y is posterior


def chaikin(pts, it=4):
    P = np.asarray(pts, float)
    for _ in range(it):
        Q = [P[0]]
        for a, b in zip(P[:-1], P[1:]):
            Q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        Q.append(P[-1])
        P = np.array(Q)
    return smooth_path(P, 160)


# trigeminal ganglion: medial, posterior and superior to the molars (middle cranial fossa, Meckel's cave)
GANG = np.array([lx - 1.7, y8 + 2.5, OCC_Z + 3.7])
# V3 · inferior alveolar nerve: mental foramen (below 34/35) → canal below the apices → up the ramus to the
# mandibular foramen → foramen ovale → ganglion
z_can = min(p[2] for p in lower_apices.values()) - 0.25
v3 = chaikin([
    np.array([lower_apices[34][0] + 0.1, lower_apices[34][1], z_can + 0.05]),
    np.array([lx, lower_apices[36][1], z_can - 0.08]),
    np.array([lx - 0.05, y8, z_can - 0.05]),
    np.array([lx - 0.15, y8 + 1.1, z_can + 0.5]),
    np.array([lx - 0.35, y8 + 1.5, OCC_Z + 0.2]),  # mandibular foramen (≈ occlusal level)
    np.array([lx - 1.0, y8 + 2.1, OCC_Z + 2.2]),  # foramen ovale
    GANG,
])
# V2 · posterior / middle superior alveolar nerves above the apices → maxillary tuberosity →
# pterygopalatine fossa → foramen rotundum → ganglion
z_up = max(p[2] for p in upper_apices.values()) + 0.25
v2 = chaikin([
    np.array([upper_apices[24][0] + 0.1, upper_apices[24][1], z_up]),
    np.array([ux + 0.05, upper_apices[26][1], z_up + 0.05]),
    np.array([ux, upper_apices[28][1] + 0.35, z_up + 0.3]),
    np.array([ux - 0.45, upper_apices[28][1] + 0.9, z_up + 1.1]),  # pterygopalatine fossa
    np.array([ux - 1.2, y8 + 1.9, OCC_Z + 3.4]),  # foramen rotundum
    GANG,
])
BRAIN = GANG + np.array([-1.0, 1.0, 0.6])  # sensory root → trigeminal nucleus (brainstem)
root = chaikin([GANG, GANG + np.array([-0.5, 0.45, 0.4]), BRAIN])


def twigs(main, apices, upper):
    """dental branches from the nerve to each apex"""
    out = []
    for f, a in apices.items():
        j = main[np.argmin(np.linalg.norm(main - a, axis=1))]
        out.append(smooth_path([j, (j + a) / 2 + np.array([0.0, 0.0, 0.05 if upper else -0.05]), a], 14))
    return out


def nerve_mesh(name, main, branches, r_main, r_br):
    """vertex colour R = position along the signal path (0 start … 1 ganglion); branches run apex → junction"""
    V, Fc, U = tube(main, r_main, r_main * 1.15, 16)
    parts, cols = [(V, Fc)], [U]
    L = len(main)
    for b in branches:
        j = int(np.argmin(np.linalg.norm(main - b[0], axis=1))) / (L - 1)
        Vb, Fb, Ub = tube(b[::-1], r_br * 0.7, r_br, 10)
        parts.append((Vb, Fb))
        cols.append(j - 0.06 * (1 - Ub))
    P, F = joined(parts)
    u = np.clip(np.concatenate(cols), 0, 1)
    teeth.write(name, P, F.tolist(), np.stack([u, u * 0, u * 0], 1))
    return {"junctions": [float(int(np.argmin(np.linalg.norm(main - b[0], axis=1))) / (L - 1)) for b in branches]}


J3 = nerve_mesh("nerve_v3", v3, twigs(v3, lower_apices, False), 0.065, 0.02)
J2 = nerve_mesh("nerve_v2", v2, twigs(v2, upper_apices, True), 0.06, 0.018)
nerve_mesh("nerve_root", root, [], 0.085, 0.02)

def ellipsoid(c, r, n=40):
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n, endpoint=False), indexing="ij")
    P = np.stack([np.sin(th) * np.cos(ph) * r[0], np.sin(th) * np.sin(ph) * r[1], np.cos(th) * r[2]], -1).reshape(-1, 3) + c
    F = []
    m = 2 * n
    for i in range(n - 1):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            F += [(a, b, b + m), (a, b + m, a + m)]
    return P, F


# trigeminal (semilunar) ganglion: a flat crescent-like body ≈ 1.5 × 0.5 cm, and the brainstem nucleus
g = ellipsoid(GANG, (0.42, 0.2, 0.16))
teeth.write("ganglion", g[0], g[1], None)
nb = ellipsoid(BRAIN, (0.32, 0.32, 0.32))
teeth.write("nucleus", nb[0], nb[1], None)

# ------------------------------------------------------------------ write the teeth
def shell(P, F, d=0.018):
    """offset copy along vertex normals (the glow shell must not z-fight the tooth)"""
    me = bpy.data.meshes.new("sh")
    me.from_pydata(P.tolist(), [], F.tolist())
    me.update()
    N = np.array([v.normal[:] for v in me.vertices])
    return P + d * N



for f, (P, F) in sorted(T.items()):
    if f in (26, 36):
        continue
    P2, F2 = subdivide(P, F, 2)
    teeth.write(f"tooth_{f}", P2, F2.tolist(), colours(P2, is_upper(f)))
    if f in (25, 27, 35, 37):  # neighbours that can light up ("pain felt here")
        teeth.write(f"shell_{f}", shell(P2, F2), F2.tolist(), None)
teeth.write("hero26", H26[0], H26[1].tolist(), colours(H26[0], True))
teeth.write("pulp26", P26[0], P26[1].tolist(), np.tile(teeth.COL["pulp"], (len(P26[0]), 1)))
teeth.write("hero36", H36[0], H36[1].tolist(), colours(H36[0], False))
teeth.write("shell_26", shell(*H26), H26[1].tolist(), None)
teeth.write("shell_36", shell(*H36), H36[1].tolist(), None)
teeth.write("gp36", GP[0], GP[1].tolist(), np.tile(np.array([0.85, 0.28, 0.12]), (len(GP[0]), 1)))


# ------------------------------------------------------------------ anchors (three.js frame)
def three(p):
    return [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]


def crown_top(P, upper):
    return P[np.argmin(P[:, 2])] if upper else P[np.argmax(P[:, 2])]


A = {
    "c26": three(H26[0].mean(0)), "c36": three(H36[0].mean(0)),
    "crown26": three(crown_top(H26[0], True)), "crown36": three(crown_top(H36[0], False)),
    "pulp26": three(P26[0].mean(0)),
    "apex26": three(upper_apices[26]), "apex36": three(lower_apices[36]),
    "c25": three(T[25][0].mean(0)), "c27": three(T[27][0].mean(0)), "c35": three(T[35][0].mean(0)), "c37": three(T[37][0].mean(0)),
    "c16": three(T[16][0].mean(0)), "c46": three(T[46][0].mean(0)), "c11": three(T[11][0].mean(0)),
    "gang": three(GANG), "brain": three(BRAIN), "v2mid": three(v2[60]), "v3mid": three(v3[60]),
    "occz": OCC_Z, "path_v2": [three(v2[i]) for i in np.linspace(0, len(v2) - 1, 33).round().astype(int)], "path_v3": [three(v3[i]) for i in np.linspace(0, len(v3) - 1, 33).round().astype(int)], "path_root": [three(root[i]) for i in np.linspace(0, len(root) - 1, 33).round().astype(int)], "u26": J2["junctions"][2], "u36": J3["junctions"][2],
}
json.dump(A, open(os.path.join(OUT, "anchors.json"), "w"), indent=1)
print("anchors", A)
