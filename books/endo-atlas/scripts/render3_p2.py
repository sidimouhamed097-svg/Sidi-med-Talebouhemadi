"""ENDODONTİ KLİNİK ATLASI · v3 · page 2 plates: access cavity of the micro-CT maxillary first molar
(Melbourne Dental School, CC BY 4.0). Same access geometry rules as v1/v2 (render_p2.py: outline from the orifices
and the chamber footprint, funnel walls, floor never cut), v3 tissues (tissue3.py) and, at every step, the tissue
removed IN THAT STEP drawn as a translucent cyan volume, with its volume in mm³ (written to the JSON).

  v3p2_s1  plan: intact occlusal surface; the whole planned access shown as the volume to be removed
  v3p2_s2  penetration: ISO 014 round carbide bur into the chamber at its widest point (removed: penetration)
  v3p2_s3  roof removal with a safety-tip bur (removed: roof and overhangs)
  v3p2_s4  coronal pulp removed: floor, dentin map, orifices (removed: coronal pulp tissue, shown red-translucent)
  v3p2_s5  orifice search with a DG-16 explorer along the MB–P line (nothing removed)
  v3p2_s6  vertical section through the MB and P orifices: straight-line access, floor intact

python render3_p2.py <atlas06> <outDir> [--samples 128] [--scale 1] [--only a,b]
"""
import json
import math
import os
import sys

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 128
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402
import scipy.ndimage as nd  # noqa: E402

import u26_model  # noqa: E402

_outline_sd = u26_model.U26.outline_sd


def _outline_main(self):
    """as U26.outline_sd, keeping only the main outline piece (a one-pixel chamber island would open a pit)"""
    sd = _outline_sd(self)
    for attr in ("_sd", "_sd_floor"):
        a = getattr(self, attr)
        lab, n = nd.label(a < 0)
        if n > 1:  # rebuild the 2D signed distance from the main piece only
            sz = np.bincount(lab.ravel()); sz[0] = 0
            main = lab == sz.argmax()
            far = (nd.distance_transform_edt(~main) * self.step).astype(a.dtype)
            a = np.where(main, a, np.maximum(far, np.abs(a)))
            setattr(self, attr, a)
    return self._sd


u26_model.U26.outline_sd = _outline_main
sys.argv = [sys.argv[0], DIR, os.path.join(OUT, "_v1"), "--only", "none"]
import render_p2 as P  # noqa: E402  (fields, outline, orifices; runs no jobs)

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import atlas_scene as A  # noqa: E402
from instruments import explorer_dg16, round_bur, safety_tip_bur  # noqa: E402
from tissue3 import Tooth26, mat_metal3, mat_pulp3, mat_removed, mat_tooth3, studio_world  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

M, o, st = P.M, P.o, P.st
T3 = Tooth26(DIR)
C_FLOOR = np.array([0.34, 0.25, 0.17])  # chamber floor: darker than the walls (Krasner & Rankow, law of colour change)
EXPO = float(os.environ.get("V3_EXPO", "-0.4"))


def colour(S_rem):
    cut = (lambda p: sample(S_rem, o, st, p)) if S_rem is not None else None

    def f(p):
        c = T3.colour(p, cut=cut)
        dp = sample(P.S_P, o, st, p)
        r = sample(S_rem, o, st, p) if S_rem is not None else np.full(len(p), 9.0)
        outer = (-sample(P.S_T, o, st, p) < 0.05) & (r > 0.03)
        # pulp-chamber walls and floor exposed after the pulp is removed: dentin, floor darker
        inner = (np.abs(dp) < 0.12) & ~outer
        low = np.clip((M.Z_FLOOR + 0.9 - p[:, 2]) / 0.5, 0, 1)
        wf = inner * low
        rgb = c[:, :3] * (1 - wf[:, None]) + C_FLOOR * wf[:, None]
        rgb = np.where((inner & (low < 1))[:, None], rgb * 0.92, rgb)
        code = np.where(inner, 0.5, c[:, 3])
        # fissure staining on the occlusal enamel (curvature proxy)
        lap = sample(P.LAP, o, st, p)
        stain = np.where(outer & (c[:, 3] > 0.9), np.clip(-lap * 0.06 - 0.06, 0, 0.14), 0)
        rgb = rgb - stain[:, None] * np.array([0.25, 0.4, 0.6])
        ao = np.where(outer, np.clip(lap * 0.12, -0.2, 0), 0)
        rgb = rgb * (1 + ao[:, None])
        return np.concatenate([np.clip(rgb, 0, 1), code[:, None]], 1)

    return f


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.exposure = EXPO
    studio_world(sc, 0.5)
    return sc


def link(sc, me, mat, name):
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.shadow_terminator_geometry_offset = 0.6
    ob.visible_shadow = name not in ("removed",)
    sc.collection.objects.link(ob)
    return ob


HARD = np.maximum(P.S_T, -P.S_P)  # hard tissue (pulp space hollow)


def removed_sdf(S_now, S_before):
    """hard tissue inside the cutter of this step and outside the cutter of the previous step"""
    s = np.maximum(HARD, S_now)
    if S_before is not None:
        s = np.maximum(s, -S_before)
    return s


def vol(sdf):
    return float((sdf < 0).sum() * st ** 3)


def build(sc, S_rem, pulp_tissue, keep=None, ghost=None, ghost_pulp=None):
    me = sdf_mesh("tooth", P.solid_sdf(S_rem, keep), o, st, colour(S_rem))
    link(sc, me, mat_tooth3(), "tooth")
    if pulp_tissue:
        link(sc, sdf_mesh("pulp", P.S_CHP if keep is None else np.maximum(P.S_CHP, keep), o, st), mat_pulp3(), "pulp")
    if ghost is not None and vol(ghost) > 0.05:
        link(sc, sdf_mesh("removed", ghost if keep is None else np.maximum(ghost, keep), o, st), mat_removed(), "removed")
    if ghost_pulp is not None:
        link(sc, sdf_mesh("removed", ghost_pulp, o, st), mat_removed("removedP", (1.0, 0.3, 0.3), core=0.0, strength=1.2), "removed")


def lights(sc, tgt):
    t = Vector(tgt)
    A.area(sc, "coax", t + Vector((0, -14, 110)), t, 40, (1, 0.97, 0.92), 10000)  # operating light
    A.area(sc, "rake", t + Vector((-85, 40, 30)), t, 8, (1, 0.95, 0.88), 20000)  # raking: cusp relief
    A.area(sc, "side", t + Vector((-70, -60, 50)), t, 40, (0.92, 0.96, 1), 6000)
    A.area(sc, "rim", t + Vector((60, 70, 40)), t, 20, (0.9, 0.95, 1), 7000)


def occl(sc, tilt, ortho, tgt, az=0.0):
    a, b = math.radians(tilt), math.radians(az)
    pos = Vector(tgt) + Vector((math.sin(b) * math.sin(a), -math.cos(b) * math.sin(a), math.cos(a))) * 150
    return A.camera(sc, pos, tgt, up=(0, 1, 0), ortho=ortho)


def stage(name, S_rem, pulp, tilt, ortho, extra=None, tgt=None, w=1100, h=1350, az=0.0, ghost=None, ghost_pulp=None,
          removed_mm3=None):
    sc = fresh(w, h)
    build(sc, S_rem, pulp, ghost=ghost, ghost_pulp=ghost_pulp)
    tgt = tgt or (0, 0.3, M.Z_FLOOR + 2.0)
    cam = occl(sc, tilt, ortho * max(w, h) / w, tgt, az)
    lights(sc, tgt)
    if extra:
        extra(sc)
    pts = {f"ori_{k}": v for k, v in P.ORI_N.items()}
    zt = M.Z_TOP - 0.9
    pts.update({f"o{i:03d}": [float(x), float(y), zt] for i, (x, y) in enumerate(P.OUTL[::4])})
    P.OUT = OUT
    P.save_json(name, sc, cam, pts)
    js = json.load(open(os.path.join(OUT, name + ".json")))
    js["removed_mm3"] = removed_mm3
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    A.render(sc, os.path.join(OUT, name + ".png"))


CXY = P.cxy


def bur(sc):
    tip = (float(CXY[0]), float(CXY[1]), M.Z_ROOF - 0.25)
    round_bur("bur", tip, (0.08, -0.12, 1.0), mat_metal3("carb", "carbide"), mat_metal3("shank", "steel"))


def endo_z(sc):
    k = np.argmax(P.OUTL[:, 0] * M.MS)
    edge = P.OUTL[k]
    tip = (float(edge[0] * 0.8 + CXY[0] * 0.2), float(edge[1] * 0.8 + CXY[1] * 0.2), M.Z_ROOF - 0.4)
    safety_tip_bur("ez", tip, (0.12 * M.MS, -0.15, 1.0), mat_metal3("carb", "carbide"), mat_metal3("shank", "steel"))


def explorer(sc):
    # this specimen: one ribbon MB canal; the search runs along the MB–P groove, palatal to the MB orifice
    mb, pp = np.array(P.ORI_N["MB"]), np.array(P.ORI_N["P"])
    q = mb + (pp - mb) * 0.25
    tip = (float(q[0]), float(q[1]), M.Z_FLOOR - 0.05)
    top = np.array([float(P.OUTL[:, 0].mean()), float(P.OUTL[:, 1].mean()) - 1.5, M.Z_TOP + 2.0])
    explorer_dg16("dg16", tip, top - np.array(tip), mat_metal3("explorer", "steel"))


S_ACC = np.minimum(np.minimum(P.S_CUT, P.S_BUR), P.S_CHP)
np.savez_compressed(os.path.join(OUT, "access_sdf.npz"), acc=np.minimum(P.S_CUT, P.S_BUR).astype(np.float16))  # for page 3
S_S3 = np.maximum(np.minimum(P.S_CUT, P.S_BUR), (M.Z_ROOF - 0.5) - P.Zg)
ori = {k: np.array(v) for k, v in P.ORI_N.items()}
G1 = removed_sdf(np.minimum(P.S_CUT, P.S_BUR), None)  # the whole planned access (hard tissue)
G2 = removed_sdf(P.S_BUR, None)
G3 = removed_sdf(S_S3, P.S_BUR)
GP = (P.S_CHP + 0.01).astype(np.float32)  # coronal pulp tissue removed in s4 (down to the orifices)
G4h = removed_sdf(np.minimum(P.S_CUT, P.S_BUR), S_S3)  # remaining wall shaping to the final outline


def sagittal():
    a, b = ori["MB"][:2], ori["P"][:2]
    t = (b - a) / np.linalg.norm(b - a)
    n = np.array([-t[1], t[0]])
    if n[1] > 0:
        n = -n
    plane = (P.Xg - a[0]) * n[0] + (P.Yg - a[1]) * n[1]
    keep = (-plane).astype(np.float32)
    sc = fresh(1100, 1500)
    col = colour(S_ACC)

    def col2(p):
        c = col(p)
        cc = T3.colour(p, cut=lambda q: sample(keep, o, st, q))  # tissue layers on the section face
        face = np.abs(sample(keep, o, st, p)) < 0.035
        c[face] = cc[face]
        return c
    me = sdf_mesh("tooth", P.solid_sdf(S_ACC, keep), o, st, col2)
    link(sc, me, mat_tooth3(), "tooth")
    rest = np.maximum(np.maximum(P.S_P + 0.01, P.Zg - (M.Z_FLOOR - 0.15)), keep)  # radicular pulp stays
    link(sc, sdf_mesh("pulpR", rest, o, st), mat_pulp3(), "pulpR")
    mid = (a + b) / 2
    tgt = Vector((float(mid[0]), float(mid[1]), 0.6))
    cam = A.camera(sc, tgt - Vector((n[0], n[1], 0)) * 150, tgt, up=(0, 0, 1), ortho=20.0)
    A.area(sc, "key", tgt + Vector((-n[0] * 60 - 40 * t[0], -n[1] * 60 - 40 * t[1], 50)), tgt, 40, (1, 0.97, 0.92), 15000)
    A.area(sc, "fill", tgt + Vector((-n[0] * 70 + 50 * t[0], -n[1] * 70 + 50 * t[1], -10)), tgt, 60, (0.9, 0.95, 1), 3000)
    A.area(sc, "top", tgt + Vector((0, 0, 110)), tgt, 40, (1, 0.97, 0.92), 6000)
    pts = {"ori_MB": ori["MB"].tolist(), "ori_P": ori["P"].tolist(),
           "up_MB": (ori["MB"] + np.array([0, 0, M.Z_TOP + 1.5 - ori["MB"][2]])).tolist(),
           "floor": [float(mid[0]), float(mid[1]), M.Z_FLOOR], "roof": [float(mid[0]), float(mid[1]), M.Z_ROOF]}
    P.OUT = OUT
    P.save_json("v3p2_s6", sc, cam, pts)
    A.render(sc, os.path.join(OUT, "v3p2_s6.png"))


ctr = (float(np.mean([v[0] for v in P.ORI_N.values()])), float(np.mean([v[1] for v in P.ORI_N.values()])), M.Z_FLOOR + 0.5)
jobs = {
    "v3p2_s1": lambda: stage("v3p2_s1", None, False, 0, 11.5, removed_mm3=round(vol(G1), 1)),
    "v3p2_s2": lambda: stage("v3p2_s2", P.S_BUR, True, 32, 11.5, bur, az=-20, ghost=G2, removed_mm3=round(vol(G2), 1)),
    "v3p2_s3": lambda: stage("v3p2_s3", S_S3, True, 30, 11.5, endo_z, az=-20, ghost=G3, removed_mm3=round(vol(G3), 1)),
    "v3p2_s4": lambda: stage("v3p2_s4", S_ACC, False, 0, 8.5, tgt=ctr, ghost=G4h, ghost_pulp=GP,
                             removed_mm3=round(vol(G4h), 1)),
    "v3p2_s5": lambda: stage("v3p2_s5", S_ACC, False, 14, 7.0, explorer, tgt=ctr, removed_mm3=0.0),
    "v3p2_s6": sagittal,
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
