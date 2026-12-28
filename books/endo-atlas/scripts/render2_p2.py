"""ENDODONTİ KLİNİK ATLASI · v2 · page 2 plates: access cavity of the maxillary first molar (Dundee, CC BY 4.0).

Same SDF booleans as v1 (render_p2.py: outline from the traced orifices, funnel walls, floor never cut), with
v2 materials (moist enamel/dentin, darker floor) and instruments modelled to catalogue proportions:
  v2p2_s1  plan: intact occlusal surface (outline drawn on the page)
  v2p2_s2  penetration: ISO 014 carbide round bur (FG) entering the chamber at its widest point
  v2p2_s3  roof removal: safety-tip tapered carbide bur along the wall, pulp horns opened
  v2p2_s4  floor and orifices after the coronal pulp is removed (occlusal, all orifices visible)
  v2p2_s5  MB2 search with a DG-16 type explorer on the MB–P line
  v2p2_s6  section through MB and P orifices: straight-line access, floor intact

python render2_p2.py <atlasDir> <outDir> [--samples 96] [--scale 1] [--only a,b]
"""
import math
import os
import sys

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], DIR, os.path.join(OUT, "_v1"), "--only", "none"]
import render_p2 as P  # noqa: E402  (fields, outline, orifices; runs no jobs)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import atlas_scene as A  # noqa: E402
from instruments import explorer_dg16, round_bur, safety_tip_bur  # noqa: E402
from materials_clinical import mat_carbide, mat_steel, mat_surface, mat_tissue  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

M, o, st = P.M, P.o, P.st
C_EN_OUT = np.array([0.88, 0.85, 0.75])
C_EN_CUT = np.array([0.90, 0.89, 0.84])
C_DEN = np.array([0.86, 0.71, 0.47])
C_CEM = np.array([0.80, 0.66, 0.44])
C_FLOOR = np.array([0.40, 0.29, 0.18])
C_PULP = np.array([0.55, 0.07, 0.08])
rng = np.random.default_rng(11)


def colour(S_rem):
    """RGB + gloss: outer enamel 1.0, cut enamel 0.6, cut dentin 0.35, floor 0.25, cementum 0.1"""
    def f(p):
        e = sample(P.en_f, o, st, p)
        dt = -sample(P.S_T, o, st, p)
        r = sample(S_rem, o, st, p) if S_rem is not None else np.full(len(p), 9.0)
        dp = sample(P.S_P, o, st, p)
        outer = (dt < 0.05) & (r > 0.03)
        crown = e > 0.5
        cs = np.zeros(len(p), bool)
        if outer.any():
            cs[outer] = P.crown_surface(p[outer])
        c = np.where(crown[:, None], C_EN_CUT, C_DEN)
        g = np.where(crown, 0.6, 0.35)
        c = np.where((outer & cs)[:, None], C_EN_OUT, c)
        g = np.where(outer & cs, 0.8, g)
        c = np.where((outer & ~cs)[:, None], C_CEM, c)
        g = np.where(outer & ~cs, 0.1, g)
        near = np.clip(1 - np.minimum(np.abs(dp), np.abs(r)) / 0.25, 0, 1)
        low = np.clip((M.Z_FLOOR + 0.8 - p[:, 2]) / 0.4, 0, 1)
        wf = near * low * (~outer)
        c = c * (1 - wf[:, None]) + C_FLOOR * wf[:, None]
        g = g * (1 - wf) + 0.25 * wf
        lap = sample(P.LAP, o, st, p)
        ao = np.where(outer, np.clip(lap * 0.3, -0.35, 0), 0)  # fissures slightly darker
        stain = np.where(outer & cs, np.clip(-lap * 0.08 - 0.02, 0, 0.12), 0)  # faint fissure staining
        c = c * (1 + ao[:, None]) - stain[:, None] * np.array([0.2, 0.35, 0.55])
        c = c * (1 + rng.normal(0, 0.006, (len(p), 1)))
        return np.concatenate([c, g[:, None]], 1)

    return f


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.exposure = 0.35
    return sc


def build(sc, S_rem, pulp_tissue, keep=None):
    me = sdf_mesh("tooth", P.solid_sdf(S_rem, keep), o, st, colour(S_rem))
    me.materials.append(mat_surface("toothS", 0.1))
    ob = bpy.data.objects.new("tooth", me)
    ob.shadow_terminator_geometry_offset = 0.8
    ob.shadow_terminator_normal_offset = 0.15
    sc.collection.objects.link(ob)
    if pulp_tissue:
        pm = sdf_mesh("pulp", P.S_CHP, o, st, lambda p: np.tile(C_PULP, (len(p), 1)) * (1 + rng.normal(0, 0.05, (len(p), 1))))
        pm.materials.append(mat_tissue("pulpT", 0.25, 0.35, 0.5))
        sc.collection.objects.link(bpy.data.objects.new("pulp", pm))
    return ob


def lights(sc, tgt):
    t = Vector(tgt)
    A.area(sc, "coax", t + Vector((0, -14, 110)), t, 40, (1, 0.97, 0.92), 11000)  # operating light
    A.area(sc, "rake", t + Vector((-85, 40, 30)), t, 8, (1, 0.95, 0.88), 24000)  # raking: cusp relief
    A.area(sc, "side", t + Vector((-70, -60, 50)), t, 40, (0.92, 0.96, 1), 8000)
    A.area(sc, "rim", t + Vector((60, 70, 40)), t, 30, (0.9, 0.95, 1), 6000)


def occl(sc, tilt, ortho, tgt, az=0.0):
    a, b = math.radians(tilt), math.radians(az)
    pos = Vector(tgt) + Vector((math.sin(b) * math.sin(a), -math.cos(b) * math.sin(a), math.cos(a))) * 150
    return A.camera(sc, pos, tgt, up=(0, 1, 0), ortho=ortho)


def stage(name, S_rem, pulp, tilt, ortho, extra=None, tgt=None, keep=None, w=1100, h=1350, az=0.0):
    sc = fresh(w, h)
    build(sc, S_rem, pulp, keep)
    tgt = tgt or (0, 0.3, M.Z_FLOOR + 2.0)
    cam = occl(sc, tilt, ortho * max(w, h) / w, tgt, az)  # ortho = visible width (Blender fits the larger side)
    lights(sc, tgt)
    if extra:
        extra(sc)
    pts = {f"ori_{k}": v for k, v in P.ORI_N.items()}
    zt = M.Z_TOP - 0.9
    pts.update({f"o{i:03d}": [float(x), float(y), zt] for i, (x, y) in enumerate(P.OUTL[::4])})
    P.OUT = OUT
    P.save_json(name, sc, cam, pts)
    A.render(sc, os.path.join(OUT, name + ".png"))


CXY = P.cxy


def bur(sc):
    tip = (float(CXY[0]), float(CXY[1]), M.Z_ROOF - 0.25)
    round_bur("bur", tip, (0.08, -0.12, 1.0), mat_carbide(), mat_steel("shank", rough=0.15))


def endo_z(sc):
    # along the mesial wall of the opened chamber, tip resting at roof level (non-cutting tip toward the floor)
    k = np.argmax(P.OUTL[:, 0] * M.MS)
    edge = P.OUTL[k]
    tip = (float(edge[0] * 0.8 + CXY[0] * 0.2), float(edge[1] * 0.8 + CXY[1] * 0.2), M.Z_ROOF - 0.4)
    safety_tip_bur("ez", tip, (0.12 * M.MS, -0.15, 1.0), mat_carbide(), mat_steel("shank", rough=0.15))


def explorer(sc):
    tip = (P.ORI_N["MB2"][0], P.ORI_N["MB2"][1], M.Z_FLOOR - 0.1)
    top = np.array([float(P.OUTL[:, 0].mean()), float(P.OUTL[:, 1].mean()) - 1.5, M.Z_TOP + 2.0])
    d = top - np.array(tip)
    explorer_dg16("dg16", tip, d, mat_steel("explorer", rough=0.12))


S_ACC = np.minimum(np.minimum(P.S_CUT, P.S_BUR), P.S_CHP)
ori = {k: np.array(v) for k, v in P.ORI_N.items()}


def sagittal():
    """vertical cut through the MB and P orifices; the camera looks at the cut face from the removed side"""
    a, b = ori["MB"][:2], ori["P"][:2]
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])  # in-plane normal
    if n[0] * 0 + n[1] > 0:  # keep the buccal-distal half; look from the other side
        n = -n
    plane = (P.Xg - a[0]) * n[0] + (P.Yg - a[1]) * n[1]
    keep = (-plane).astype(np.float32)  # solid only where plane >= 0 … i.e. keep side +n
    sc = fresh(1100, 1500)
    build(sc, S_ACC, False, keep=keep)
    mid = (a + b) / 2
    tgt = Vector((float(mid[0]), float(mid[1]), 0.6))
    cam = A.camera(sc, tgt - Vector((n[0], n[1], 0)) * 150, tgt, up=(0, 0, 1), ortho=20.0)
    A.area(sc, "key", tgt + Vector((-n[0] * 60 - 40 * t[0], -n[1] * 60 - 40 * t[1], 50)), tgt, 40, (1, 0.97, 0.92), 16000)
    A.area(sc, "fill", tgt + Vector((-n[0] * 70 + 50 * t[0], -n[1] * 70 + 50 * t[1], -10)), tgt, 60, (0.9, 0.95, 1), 5000)
    A.area(sc, "top", tgt + Vector((0, 0, 110)), tgt, 40, (1, 0.97, 0.92), 8000)
    pts = {"ori_MB": ori["MB"].tolist(), "ori_P": ori["P"].tolist(),
           "up_MB": (ori["MB"] + np.array([0, 0, M.Z_TOP + 1.5 - ori["MB"][2]])).tolist(),
           "floor": [float(mid[0]), float(mid[1]), M.Z_FLOOR], "roof": [float(mid[0]), float(mid[1]), M.Z_ROOF]}
    P.OUT = OUT
    P.save_json("v2p2_s6", sc, cam, pts)
    A.render(sc, os.path.join(OUT, "v2p2_s6.png"))


ctr = (float(np.mean([v[0] for v in P.ORI_N.values()])), float(np.mean([v[1] for v in P.ORI_N.values()])), M.Z_FLOOR + 0.5)
jobs = {
    "v2p2_s1": lambda: stage("v2p2_s1", None, False, 0, 11.5),
    "v2p2_s2": lambda: stage("v2p2_s2", P.S_BUR, True, 32, 11.5, bur, az=-20),
    "v2p2_s3": lambda: stage("v2p2_s3", np.maximum(np.minimum(P.S_CUT, P.S_BUR), (M.Z_ROOF - 0.5) - P.Zg), True, 30, 11.5, endo_z, az=-20),
    "v2p2_s4": lambda: stage("v2p2_s4", S_ACC, False, 0, 8.5, tgt=ctr),
    "v2p2_s5": lambda: stage("v2p2_s5", S_ACC, False, 14, 7.0, explorer, tgt=ctr),
    "v2p2_s6": sagittal,
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
