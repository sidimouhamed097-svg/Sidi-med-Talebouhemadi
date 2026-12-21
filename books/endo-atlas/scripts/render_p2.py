"""
Endodontic Atlas · page 2 plates: access cavity preparation of the maxillary first molar (Dundee u26, CC BY 4.0).

Every stage is a real boolean operation on signed distance fields of the licensed tooth and its pulp
(u26_sdf.npz), re-meshed with marching cubes and coloured by tissue on the cut faces
(enamel / dentin / pulp tissue / darker chamber floor):
  p2_s1  intact crown, occlusal view (planned outline drawn on the page from p2_s1.json)
  p2_s2  initial penetration with a round bur toward the chamber
  p2_s3  roof removal: the coronal pulp is exposed
  p2_s4  pulp removed, walls refined: floor and orifices visible
  p2_s5  orifice location with an endodontic explorer (MB2 on the MB–P line)
  p2_s6  straight-line access: cleared tooth with the access, a file entering the MB canal without bending
Usage: python render_p2.py <atlasDir> <outDir> [--scale 1] [--samples 96] [--only p2_s1,...]
"""
import json
import math
import os
import sys

import bpy  # noqa: I001
import numpy as np
from mathutils import Vector
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas_scene as A  # noqa: E402
from materials_clinical import mat_cleared, mat_dyed_pulp, mat_plastic, mat_steel, mat_tissue  # noqa: E402
from u26_model import U26  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)

M = U26(DIR)
o, st = M.origin, M.step
sd = np.load(os.path.join(DIR, "u26_sdf.npz"))
S_T = sd["tooth"]
S_P = nd.gaussian_filter(sd["pulp"], 1.0)  # the pulp mesh has small holes: smooth its distance field
Xg, Yg, Zg = np.meshgrid(M.xs, M.ys, M.zs, indexing="ij")
enamel = M.enamel()
en_f = nd.gaussian_filter(enamel.astype(np.float32), 1.2)
LAP = nd.gaussian_filter(nd.laplace(nd.gaussian_filter(S_T, 1.0)), 2.0) / (st * st)  # mean-curvature proxy
S_CUT = M.cutter_sdf()
cxy = np.argwhere(M.chamber_xy).mean(0) * st + o[:2]
# round bur Ø1.4 mm, down into the roof
S_BUR = np.maximum(np.hypot(Xg - cxy[0], Yg - cxy[1]) - 0.7, (M.Z_ROOF - 0.25) - Zg).astype(np.float32)
S_CHP = np.maximum(S_P, (M.Z_FLOOR - 0.15) - Zg)  # chamber pulp (coronal pulp tissue)
print("floor", round(M.Z_FLOOR, 2), "roof", round(M.Z_ROOF, 2), "top", round(M.Z_TOP, 2), flush=True)

from scipy.spatial import cKDTree  # noqa: E402

_KC, _KT = cKDTree(M.crown_pts), cKDTree(M.T)


def crown_surface(p):
    return _KC.query(p)[0] < _KT.query(p)[0] + 0.12


C_EN_OUT = np.array([0.78, 0.72, 0.58])
C_EN_CUT = np.array([0.80, 0.80, 0.78])
C_DEN = np.array([0.62, 0.42, 0.20])
C_CEM = np.array([0.58, 0.43, 0.24])
C_FLOOR = np.array([0.24, 0.16, 0.10])
C_PULP = np.array([0.52, 0.05, 0.06])
rng = np.random.default_rng(7)


def colour(S_rem):
    def f(p):
        e = sample(en_f, o, st, p)
        dt = -sample(S_T, o, st, p)  # depth below the outer surface
        r = sample(S_rem, o, st, p) if S_rem is not None else np.full(len(p), 9.0)
        dp = sample(S_P, o, st, p)
        outer = (dt < 0.05) & (r > 0.03)
        crown = e > 0.5
        c = np.where(crown[:, None], C_EN_CUT, C_DEN)
        cs = np.zeros(len(p), bool)
        if outer.any():
            cs[outer] = crown_surface(p[outer])
        c = np.where((outer & cs)[:, None], C_EN_OUT, c)
        c = np.where((outer & ~cs)[:, None], C_CEM, c)
        near = np.clip(1 - np.minimum(np.abs(dp), np.abs(r)) / 0.2, 0, 1)
        low = np.clip((M.Z_FLOOR + 0.7 - p[:, 2]) / 0.35, 0, 1)
        wf = near * low * (~outer)
        c = c * (1 - wf[:, None]) + C_FLOOR * wf[:, None]
        lap = sample(LAP, o, st, p)
        ao = np.where(outer, np.clip(lap * 0.35, -0.45, 0), 0)  # fissures and fossae a little darker
        return c * (1 + ao[:, None]) * (1 + rng.normal(0, 0.008, (len(p), 1)))

    return f


def solid_sdf(S_rem, keep=None):
    s = np.maximum(S_T, -S_P)
    if S_rem is not None:
        s = np.maximum(s, -S_rem)
    if keep is not None:
        s = np.maximum(s, keep)
    # remove sub-voxel fins where two cut surfaces meet (they render as dark slivers)
    s = nd.gaussian_filter(s, 0.9)
    m0 = s < 0
    s = np.where(m0 & ~nd.binary_opening(m0, iterations=1), np.float32(0.02), s)
    # drop loose crumbs (tiny disconnected islands left between the fields)
    m = s < 0
    lab, n = nd.label(m)
    if n > 1:
        sizes = nd.sum(m, lab, range(1, n + 1))
        big = 1 + int(np.argmax(sizes))
        s = np.where(m & (lab != big), np.float32(0.03), s)
    return s


def build(sc, S_rem, pulp_tissue, mat=None, keep=None):
    me = sdf_mesh("tooth", solid_sdf(S_rem, keep), o, st, colour(S_rem))
    me.materials.append(mat or mat_tissue("tissue", 0.48, 0.06, 0.08))
    ob = bpy.data.objects.new("tooth", me)
    ob.shadow_terminator_geometry_offset = 0.8  # marching-cubes facets: no terminator artefacts
    ob.shadow_terminator_normal_offset = 0.15
    sc.collection.objects.link(ob)
    if pulp_tissue:
        sp = S_CHP  # the coronal pulp tissue stays until it is removed (stage 4)
        pm = sdf_mesh("pulp", sp, o, st, lambda p: np.tile(C_PULP, (len(p), 1)) * (1 + rng.normal(0, 0.05, (len(p), 1))))
        pm.materials.append(mat_tissue("pulpT", 0.28, 0.35, 0.45))
        po = bpy.data.objects.new("pulp", pm)
        sc.collection.objects.link(po)
    return ob


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)


def lights(sc, tgt):
    A.area(sc, "coax", Vector(tgt) + Vector((0, -12, 110)), tgt, 45, (1, 0.97, 0.92), 9000)
    A.area(sc, "rake", Vector(tgt) + Vector((-85, 40, 30)), tgt, 7, (1, 0.95, 0.88), 26000)  # low raking light: cusps and fissures
    A.area(sc, "side", Vector(tgt) + Vector((-70, -60, 50)), tgt, 40, (0.92, 0.96, 1), 9000)
    A.area(sc, "rim", Vector(tgt) + Vector((60, 70, 40)), tgt, 30, (0.9, 0.95, 1), 5000)


def occl_cam(sc, tilt=0.0, ortho=12.5, tgt=None):
    tgt = tgt or (0, 0.3, M.Z_FLOOR + 2.0)
    a = math.radians(tilt)
    pos = Vector(tgt) + Vector((0, -math.sin(a), math.cos(a))) * 150
    return A.camera(sc, pos, tgt, up=(0, 1, 0), ortho=ortho), tgt


def visible(sc, cam, p):
    """True if nothing lies between the 3D point and the (orthographic) camera"""
    dg = bpy.context.evaluated_depsgraph_get()
    d = (cam.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()  # toward the camera
    hit, *_ = sc.ray_cast(dg, Vector(p) + d * 0.08, d)
    return not hit


def floor_point(sc, p):
    """where a vertical ray from above at the orifice's xy first meets the tooth (the visible entrance)"""
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((p[0], p[1], M.Z_TOP + 5)), Vector((0, 0, -1)))
    return list(loc) if hit else p


def save_json(name, sc, cam, pts):
    pts = {k: (floor_point(sc, v) if k.startswith("ori_") else v) for k, v in pts.items()}
    print({k: round(v[2], 2) for k, v in pts.items() if k.startswith("ori_")}, flush=True)
    hidden = [k for k, v in pts.items() if k.startswith("ori_") and not visible(sc, cam, v)]
    json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y], "hidden": hidden,
               "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}},
              open(os.path.join(OUT, name + ".json"), "w"), indent=1)


ORI = dict(M.ORI)
NAMES = {"P": "P", "DB": "DB", "MB_a": "MB", "MB_b": "MB2"}
if np.linalg.norm(ORI["MB_a"][:2] - ORI["P"][:2]) < np.linalg.norm(ORI["MB_b"][:2] - ORI["P"][:2]):
    NAMES = {"P": "P", "DB": "DB", "MB_a": "MB2", "MB_b": "MB"}
ORI_N = {NAMES[k]: v.tolist() for k, v in ORI.items()}
AP_N = {NAMES[k]: v.tolist() for k, v in M.AP.items()}
OUTL = M.outline_xy()


def stage(name, S_rem, pulp_tissue, tilt, ortho, extra=None, w=1000, h=1000, tgt=None):
    sc = fresh(w, h)
    build(sc, S_rem, pulp_tissue)
    cam, tgt = occl_cam(sc, tilt, ortho, tgt)
    lights(sc, tgt)
    if extra:
        extra(sc)
    # label the entrance on the floor (the traced orifice can sit just below it, inside the canal)
    pts = {f"ori_{k}": v for k, v in ORI_N.items()}
    zt = M.Z_TOP - 0.9
    pts.update({f"o{i:03d}": [float(x), float(y), zt] for i, (x, y) in enumerate(OUTL[::4])})
    save_json(name, sc, cam, pts)
    if "--json-only" not in args:
        A.render(sc, os.path.join(OUT, name + ".png"))


def explorer(sc):
    """endodontic explorer (DG-16 type): fine straight steel tip in the MB2 orifice"""
    tip = Vector((ORI_N["MB2"][0], ORI_N["MB2"][1], M.Z_FLOOR - 0.1))  # MB2 joins MB1 just below the floor
    top = Vector((float(OUTL[:, 0].mean()), float(OUTL[:, 1].mean()), M.Z_TOP + 2.0))
    d = (top - tip).normalized()
    L = 16.0
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.05, radius2=0.42, depth=L, location=tip + d * (L / 2))
    ob = bpy.context.active_object
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ob.data.materials.append(mat_steel("explorer"))
    bpy.ops.object.shade_smooth()


def k_file(sc, tip, direction, length=21.0, iso=15, handle=True):
    """ISO K-file: twisted square-section blade (taper .02 over 16 mm), steel shaft, ISO-coloured handle"""
    d = Vector(direction).normalized()
    blade = 16.0
    n_seg, n_ang = 220, 4
    r0 = iso / 200.0  # tip diameter (mm) / 2
    verts, faces = [], []
    q = d.to_track_quat("Z", "Y")
    for i in range(n_seg + 1):
        t = i / n_seg
        z = t * blade
        r = r0 + 0.01 * z  # .02 taper → radius +0.01 mm per mm
        tw = z * 2.0 * math.pi / 1.1  # ≈1 twist per 1.1 mm
        for k in range(n_ang * 2):
            a = tw + k * math.pi / n_ang
            rr = r if k % 2 == 0 else r * 0.62  # square section: corners and flats
            p = Vector((rr * math.cos(a), rr * math.sin(a), z))
            verts.append(Vector(tip) + q @ p)
    m = n_ang * 2
    for i in range(n_seg):
        for k in range(m):
            a, b = i * m + k, i * m + (k + 1) % m
            faces.append((a, b, b + m, a + m))
    me = bpy.data.meshes.new("kfile")
    me.from_pydata([v[:] for v in verts], [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(mat_steel("kfile", rough=0.18))
    ob = bpy.data.objects.new("kfile", me)
    sc.collection.objects.link(ob)
    # shaft + handle
    sh0 = Vector(tip) + d * blade
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r0 + 0.01 * blade, depth=length - blade, location=sh0 + d * ((length - blade) / 2))
    s = bpy.context.active_object
    s.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    s.data.materials.append(mat_steel("shaft"))
    if handle:
        col = {10: (0.35, 0.1, 0.5, 1), 15: (0.92, 0.92, 0.9, 1), 20: (0.95, 0.8, 0.1, 1), 25: (0.8, 0.08, 0.08, 1)}[iso]
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.6, depth=9, location=Vector(tip) + d * (length + 4.5))
        hd = bpy.context.active_object
        hd.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        bpy.ops.object.modifier_add(type="BEVEL")
        hd.modifiers["Bevel"].width = 0.5
        hd.modifiers["Bevel"].segments = 4
        hd.data.materials.append(mat_plastic("handle", col))
        bpy.ops.object.shade_smooth()


def s6():
    sc = fresh(1000, 1400)
    S_rem = np.minimum(np.minimum(S_CUT, S_BUR), S_CHP)
    me = sdf_mesh("tooth", np.maximum(S_T, -S_rem), o, st)
    me.materials.append(mat_cleared("cleared", (1.0, 0.92, 0.78, 1), 0.08))
    ob = bpy.data.objects.new("tooth", me)
    sc.collection.objects.link(ob)
    canals = np.maximum(S_P, Zg - (M.Z_FLOOR - 0.15))  # radicular pulp only
    pm = sdf_mesh("canals", canals, o, st)
    pm.materials.append(mat_dyed_pulp("pulpDye", (0.78, 0.05, 0.07, 1)))
    po = bpy.data.objects.new("canals", pm)
    sc.collection.objects.link(po)
    mbk = "MB"
    ori = np.array(ORI_N[mbk])
    cm = M.canal_mid([k for k, v in NAMES.items() if v == mbk][0], 0.35)
    direc = ori - cm
    direc /= np.linalg.norm(direc)
    tip = cm + 0.0 * direc
    k_file(sc, tip, direc, 21.0, 15)
    # view from mesiobuccal, roots up (anatomical position)
    tgt = Vector((ori[0], ori[1], -1.0))
    vdir = Vector((M.MS * 0.75, -0.66, 0.0)).normalized()
    cam = A.camera(sc, tgt + vdir * 200, tgt, up=(0, 0, -1), ortho=27)
    A.print_rig(sc, tgt, 90)
    pts = {"ori": ori.tolist(), "mid": cm.tolist(), "apex": AP_N[mbk], "file_top": (ori + direc * 9).tolist()}
    save_json("p2_s6", sc, cam, pts)
    A.render(sc, os.path.join(OUT, "p2_s6.png"))


jobs = {
    "p2_s1": lambda: stage("p2_s1", None, False, 0, 12.5),
    "p2_s2": lambda: stage("p2_s2", S_BUR, True, 16, 12.5),
    "p2_s3": lambda: stage("p2_s3", np.maximum(np.minimum(S_CUT, S_BUR), (M.Z_ROOF - 0.5) - Zg), True, 16, 12.5),
    "p2_s4": lambda: stage("p2_s4", np.minimum(np.minimum(S_CUT, S_BUR), S_CHP), False, 0, 10.5),
    "p2_s5": lambda: stage("p2_s5", np.minimum(np.minimum(S_CUT, S_BUR), S_CHP), False, 10, 7.5, explorer,
                           tgt=(float(np.mean([v[0] for v in ORI_N.values()])), float(np.mean([v[1] for v in ORI_N.values()])), M.Z_FLOOR)),
    "p2_s6": s6,
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    fn()
