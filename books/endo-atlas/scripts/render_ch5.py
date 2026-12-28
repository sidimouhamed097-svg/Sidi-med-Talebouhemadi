"""ENDODONTİ KLİNİK ATLASI · book · Chapter 5 plates (access cavity: drop / fall-through, calcified chamber, floor
perforation risk). Original 3D cut-away sections of the micro-CT maxillary first molar (Melbourne Dental School,
CC BY 4.0) with an ISO 014 round bur at successive depths. Reuses render3_p2.py (approved v3 tissues, fields and
access geometry), imported with --only none.

The section plane contains the bur axis (chamber centre) and runs parallel to the MB–P orifice line, so the roof,
the chamber, the floor and the furcation are all in view.

  c5_n1  normal pulp: bur in dentin, 1 mm above the roof (no drop yet)
  c5_n2  normal pulp: bur has just broken through the roof → "drop" (the head falls into the chamber)
  c5_n3  WRONG: after the drop the bur was pushed on to the floor → floor gouged, furcation thinned (removed: red)
  c5_c1  calcified chamber (SIMULATION, roof and floor moved together): bur at the same depth as c5_n2 is still in
         solid dentin: no drop
  c5_c2  WRONG: calcified chamber, the clinician keeps drilling for the drop → bur end 1 mm above the furcation (red)

Every plate JSON holds the anchors and the measured distances (cusp→roof, roof→floor, floor→furcation, bur end→furcation).
python render_ch5.py <atlas06> <outDir> [--samples 128] [--scale 1] [--only a,b]
"""
import json
import os
import sys

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
ONLY = args[args.index("--only") + 1] if "--only" in args else None
rest = []
skip = False
for a in args[2:]:
    if skip:
        skip = False
        continue
    if a == "--only":
        skip = True
        continue
    rest.append(a)
os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], DIR, OUT, "--only", "none"] + rest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render3_p2 as Q  # noqa: E402

import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

P, M, o, st, A = Q.P, Q.M, Q.o, Q.st, Q.A
SP_N = P.S_P.copy()
FUR = float(json.load(open(os.path.join(DIR, "u26.json"))).get("furcation_z", -6.6)) if os.path.exists(os.path.join(DIR, "u26.json")) else -6.6
CX, CY = float(Q.CXY[0]), float(Q.CXY[1])
ori = {k: np.array(v) for k, v in P.ORI_N.items()}
t = (ori["P"][:2] - ori["MB"][:2]); t /= np.linalg.norm(t)
n = np.array([-t[1], t[0]])
if n[1] > 0:
    n = -n
PLANE = (P.Xg - CX) * n[0] + (P.Yg - CY) * n[1]
KEEP = (-PLANE).astype(np.float32)


def calcified():
    """chamber narrowed from roof and floor (extra offset above the furcation), canals slightly narrowed"""
    Z = P.Zg.astype(np.float32)
    w = 1.0 / (1.0 + np.exp(-(Z - (FUR + 1.2)) / 0.35))
    return (SP_N + 0.08 + 0.55 * w).astype(np.float32)


SP_C = calcified()


def column(sp):
    """roof and floor heights of the pulp space on the bur axis"""
    i = int(round((CX - o[0]) / st)); j = int(round((CY - o[1]) / st))
    col = sp[i, j, :] < 0
    zs = M.zs[col & (M.zs > FUR)]
    return (float(zs.max()), float(zs.min())) if len(zs) else (None, None)


def top_on_axis():
    i = int(round((CX - o[0]) / st)); j = int(round((CY - o[1]) / st))
    col = P.S_T[i, j, :] < 0
    return float(M.zs[col].max())


ZTOP = top_on_axis()


def bur_sdf(zend):
    return np.maximum(np.hypot(P.Xg - CX, P.Yg - CY) - 0.7, zend - P.Zg).astype(np.float32)


def plate(name, sp, zend, wrong_below=None, lift=0.0):
    P.S_P = sp  # colour(), solid_sdf() read the module field
    sc = Q.fresh(1100, 1400)
    S_B = bur_sdf(zend)
    col = Q.colour(S_B)
    roof, floor = column(sp)

    def col2(p):
        c = col(p)
        cc = Q.T3.colour(p, cut=lambda q: Q.sample(KEEP, o, st, q))
        face = np.abs(Q.sample(KEEP, o, st, p)) < 0.035
        c[face] = cc[face]
        # hard tissue removed below the safe depth (roof): red on the section face and the bur track
        if wrong_below is not None:
            hard = np.maximum(P.S_T, -sp)
            near = np.abs(Q.sample(S_B, o, st, p)) < 0.12
            near &= np.hypot(p[:, 0] - CX, p[:, 1] - CY) < 0.95
            bad = near & (p[:, 2] < wrong_below) & (Q.sample(hard, o, st, p) > -0.25)
            c[bad, :3] = c[bad, :3] * 0.35 + np.array([0.85, 0.12, 0.1]) * 0.65
        return c
    me = Q.sdf_mesh("tooth", P.solid_sdf(S_B, KEEP), o, st, col2)
    Q.link(sc, me, Q.mat_tooth3(), "tooth")
    over = None
    if wrong_below is not None:  # hard tissue removed below the safe level: translucent red volume
        over = np.maximum(np.maximum(np.maximum(P.S_T, -sp), S_B), P.Zg - wrong_below).astype(np.float32)
        Q.link(sc, Q.sdf_mesh("over", np.maximum(over, KEEP - 0.35), o, st), Q.mat_removed("overM", (1.0, 0.22, 0.15), core=0.35, strength=1.4), "removed")
    pulp = np.maximum(np.maximum(sp + 0.01, KEEP), -S_B)
    if (pulp < 0).any():
        Q.link(sc, Q.sdf_mesh("pulp", pulp, o, st), Q.mat_pulp3(), "pulp")
    Q.round_bur("bur", (CX, CY, zend + lift), (0, 0, 1), Q.mat_metal3("carb", "carbide"), Q.mat_metal3("shank", "steel"))
    tgt = Vector((CX, CY, (FUR + ZTOP) / 2 + 0.5))
    cam = A.camera(sc, tgt - Vector((n[0], n[1], 0)) * 150, tgt, up=(0, 0, 1), ortho=17.0)
    A.area(sc, "key", tgt + Vector((-n[0] * 60 - 40 * t[0], -n[1] * 60 - 40 * t[1], 50)), tgt, 40, (1, 0.97, 0.92), 15000)
    A.area(sc, "fill", tgt + Vector((-n[0] * 70 + 50 * t[0], -n[1] * 70 + 50 * t[1], -10)), tgt, 60, (0.9, 0.95, 1), 3000)
    A.area(sc, "top", tgt + Vector((0, 0, 110)), tgt, 40, (1, 0.97, 0.92), 6000)
    sh = lambda z: [CX - n[0] * 0.05, CY - n[1] * 0.05, z]  # noqa: E731
    side = lambda z, d: [CX + t[0] * d, CY + t[1] * d, z]  # noqa: E731
    pts = {"bur": sh(zend + lift + 0.7), "hole": sh(zend + 0.5), "top": sh(ZTOP), "fur": side(FUR, 0.0), "end": sh(zend)}
    if roof is not None:
        pts.update({"roof": side(roof, 1.2), "floor": side(floor, 1.2), "chamber": side((roof + floor) / 2, 1.4)})
    meas = {"top_roof": None if roof is None else round(ZTOP - roof, 2), "roof_floor": None if roof is None else round(roof - floor, 2),
            "floor_fur": None if roof is None else round(floor - FUR, 2), "end_fur": round(zend - FUR, 2), "end_top": round(ZTOP - zend, 2),
            "roof": roof, "floor": floor, "fur": FUR, "ztop": ZTOP,
            "over_mm3": None if over is None else round(float((over < 0).sum() * st ** 3), 2)}
    P.OUT = OUT
    P.save_json(name, sc, cam, pts)
    js = json.load(open(os.path.join(OUT, name + ".json")))
    js["mm"] = meas
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    print(name, meas, flush=True)
    A.render(sc, os.path.join(OUT, name + ".png"))
    P.S_P = SP_N


R_N, F_N = column(SP_N)
R_C, F_C = column(SP_C)
print("normal roof/floor", R_N, F_N, "calcified", R_C, F_C, "top", ZTOP, "fur", FUR, flush=True)
JOBS = {
    "c5_n1": lambda: plate("c5_n1", SP_N, R_N + 1.0),
    "c5_n2": lambda: plate("c5_n2", SP_N, R_N - 0.3),
    "c5_n3": lambda: plate("c5_n3", SP_N, F_N - 0.6, wrong_below=F_N + 0.05, lift=1.9),
    "c5_c1": lambda: plate("c5_c1", SP_C, R_N - 0.3),
    "c5_c2": lambda: plate("c5_c2", SP_C, FUR + 1.0, wrong_below=F_C, lift=2.6),
}
for nm, fn in JOBS.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
