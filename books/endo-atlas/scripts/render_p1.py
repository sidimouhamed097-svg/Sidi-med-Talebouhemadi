"""
Endodontic Atlas · page 1 plates: pulp and root canal anatomy of the maxillary first molar (Dundee u26, CC BY 4.0).

Plates (transparent PNG + label anchors JSON):
  p1_buccal   cleared tooth, buccal view, roots up (anatomical position of a maxillary tooth)
  p1_mesial   cleared tooth, mesial view: MB1 + MB2 in the mesiobuccal root
  p1_occl     cleared tooth from occlusal: the pulp chamber and the canal orifices under the crown
  p1_floor    real section at the chamber-floor level (voxel solid), pulp removed: floor, orifices, MB2 line
Usage: python render_p1.py <atlasDir> <outDir> [--scale 1.0] [--samples 96] [--only name]
"""
import json
import os
import sys

import bpy  # noqa: I001
import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas_scene as A  # noqa: E402
from materials_clinical import mat_cleared, mat_dyed_pulp, mat_tissue  # noqa: E402
from voxel import to_mesh  # noqa: E402

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)

d = np.load(os.path.join(DIR, "u26.npz"))
lm = json.load(open(os.path.join(DIR, "u26.json")))
T, FT, Pp, FP = d["T"], d["FT"], d["Pp"], d["FP"]
tooth, pulp, origin, step = d["tooth"], d["pulp"], d["origin"], float(d["step"])
MS = lm["mesial_sign"]
SD = np.load(os.path.join(DIR, "u26_sdf.npz"))
AP = {k: np.array(v) for k, v in lm["apex"].items()}

# ---- landmarks from the pulp volume
zs = origin[2] + step * np.arange(pulp.shape[2])
ncomp = [nd.label(pulp[:, :, k])[1] if pulp[:, :, k].any() else 0 for k in range(pulp.shape[2])]
area_z = pulp.sum((0, 1)) * step * step
kmax = int(np.argmax(area_z))
k = kmax
while k > 0 and ncomp[k - 1] <= 1:
    k -= 1
Z_FLOOR = zs[k]  # chamber floor ≈ where the single chamber splits into canals
Z_ROOF = zs[np.nonzero(area_z > 0.5 * area_z.max())[0].max()]
print("chamber floor z", round(Z_FLOOR, 2), "roof z", round(Z_ROOF, 2), flush=True)

chamber = Pp[Pp[:, 2] > Z_FLOOR + 0.5]
horns = {}
for nm, sx, sy in (("MB", MS, -1), ("DB", -MS, -1), ("MP", MS, 1), ("DP", -MS, 1)):
    sel = chamber[(np.sign(chamber[:, 0]) == sx) & (np.sign(chamber[:, 1]) == sy)]
    if len(sel):
        horns[nm] = sel[np.argmax(sel[:, 2])]


def orifice(apex):
    """pulp point just below the floor closest (horizontally) to the line toward the apex"""
    sel = Pp[(Pp[:, 2] < Z_FLOOR - 0.2) & (Pp[:, 2] > Z_FLOOR - 1.2)]
    dxy = np.linalg.norm(sel[:, :2] - (0.65 * apex[:2] + 0.35 * sel[:, :2].mean(0)), axis=1)
    return sel[np.argmin(dxy)]


def mid(apex, f=0.5):
    o = orifice(apex)
    q = o + (apex - o) * f
    return Pp[np.argmin(np.linalg.norm(Pp - q, axis=1))]


ORI = {k: orifice(v) for k, v in AP.items()}
MIDS = {k: mid(v) for k, v in AP.items()}
if "orifice" in lm:  # canal-traced landmarks from relabel_u26.py
    ORI = {k: np.array(v) for k, v in lm["orifice"].items()}
    MIDS = {k: np.array(v) for k, v in lm["canal_mid"].items()}
FURC = np.array([0.0, 0.0, Z_FLOOR - 2.2])
anchors = {
    "horns": {k: v.tolist() for k, v in horns.items()},
    "orifices": {k: v.tolist() for k, v in ORI.items()},
    "canals": {k: v.tolist() for k, v in MIDS.items()},
    "apex": {k: v.tolist() for k, v in AP.items()},
    "chamber": [0.0, 0.0, (Z_FLOOR + Z_ROOF) / 2],
    "cej": [float(T[:, 0].max()), 0.0, 0.0],
}


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    return sc


def labels(sc, cam, name, groups):
    out = {}
    for g, pts in groups.items():
        out[g] = {k: A.project(sc, cam, [v])[0] for k, v in pts.items()} if isinstance(pts, dict) else A.project(sc, cam, [pts])[0]
    json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y], "anchors": out}, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def cleared(name, cam_pos, up, w, h, ortho):
    sc = fresh(w, h)
    # remeshed from the signed distance fields: removes the source mesh's internal crown seam
    from scipy.ndimage import gaussian_filter
    from voxel import sdf_mesh
    for nm, sd, mat in (("tooth", SD["tooth"], mat_cleared("cleared", (1.0, 0.86, 0.66, 1), 0.05)),
                        ("pulp", gaussian_filter(SD["pulp"], 0.7), mat_dyed_pulp("pulpDye", (0.78, 0.05, 0.07, 1)))):
        me = sdf_mesh(nm, sd, origin, step)
        me.materials.append(mat)
        sc.collection.objects.link(bpy.data.objects.new(nm, me))
    tgt = (0, 0, -2.3)
    cam = A.camera(sc, cam_pos, tgt, up=up, ortho=ortho)
    A.print_rig(sc, tgt, 90)
    labels(sc, cam, name, anchors)
    A.render(sc, os.path.join(OUT, name + ".png"))


def floor_section(name, w, h):
    """voxel solid of dentin+enamel, pulp removed, cut horizontally just above the floor; occlusal view"""
    sc = fresh(w, h)
    zcut = Z_FLOOR + 0.7
    Z = origin[2] + step * np.arange(tooth.shape[2])
    solid = tooth & ~pulp
    solid[:, :, Z > zcut] = False
    dist_out = nd.distance_transform_edt(tooth) * step  # depth below the outer surface
    dist_pulp = nd.distance_transform_edt(~pulp) * step

    def col(p):
        from voxel import sample

        dp = sample(dist_pulp, origin, step, p)
        do = sample(dist_out, origin, step, p)
        dentin = np.array([0.62, 0.42, 0.20])
        cut = np.array([0.72, 0.52, 0.28])
        floor = np.array([0.20, 0.12, 0.07])  # the floor is darker than the walls (Krasner & Rankow)
        cem = np.array([0.55, 0.38, 0.19])
        c = np.where((np.abs(p[:, 2] - zcut) < 0.12)[:, None], cut, dentin)
        near = (dp < 0.25) & (p[:, 2] < Z_FLOOR + 0.35)
        c = np.where(near[:, None], floor, c)
        c = np.where((do < 0.25)[:, None] & ~near[:, None], cem, c)
        n = np.random.default_rng(1).normal(0, 0.012, (len(p), 1))
        return c * (1 + n)

    me = to_mesh("floorsec", solid, origin, step, col, smooth=0.9)
    me.materials.append(mat_tissue("dentinCut", 0.55, 0.05, 0.1))
    o = bpy.data.objects.new("floorsec", me)
    sc.collection.objects.link(o)
    tgt = (0, 0.4, Z_FLOOR)
    cam = A.camera(sc, (0, 0.4, 150), tgt, up=(0, 1, 0), ortho=11.0)
    A.area(sc, "coax", (0, -6, 120), tgt, 40, (1, 0.97, 0.92), 26000)  # operating light, coaxial
    A.area(sc, "side", (-60, -60, 60), tgt, 40, (0.9, 0.95, 1), 9000)
    labels(sc, cam, name, {"orifices": {k: v.tolist() for k, v in ORI.items()}})
    A.render(sc, os.path.join(OUT, name + ".png"))


def root_section(name, zc, w=900, h=900):
    """1 mm slab of the root cut at height zc, seen from occlusal: dentin + cementum ring + dyed canals"""
    from voxel import sdf_mesh, sample

    sc = fresh(w, h)
    Z = origin[2] + step * np.arange(SD["tooth"].shape[2])
    slab = np.maximum(Z - zc, zc - 1.0 - Z)[None, None, :]
    St, Sp = SD["tooth"], SD["pulp"]

    def col(p):
        depth = -sample(St, origin, step, p)
        dentin, cem = np.array([0.80, 0.66, 0.46]), np.array([0.60, 0.46, 0.28])
        c = np.where((depth < 0.12)[:, None], cem, dentin)
        return c * (1 + np.random.default_rng(2).normal(0, 0.01, (len(p), 1)))

    me = sdf_mesh(name + "D", np.maximum(np.maximum(St, -Sp), slab), origin, step, col)
    me.materials.append(mat_tissue("dentinCut", 0.6, 0.05, 0.05))
    sc.collection.objects.link(bpy.data.objects.new(name + "D", me))
    me = sdf_mesh(name + "P", np.maximum(Sp, slab), origin, step)
    me.materials.append(mat_dyed_pulp("pulpDye", (0.78, 0.05, 0.07, 1)))
    sc.collection.objects.link(bpy.data.objects.new(name + "P", me))
    k = int(round((zc - origin[2]) / step))
    tsl = St[:, :, k] < 0
    ii, jj = np.nonzero(tsl)
    tgt = (float(origin[0] + step * ii.mean()), float(origin[1] + step * jj.mean()), zc)
    cam = A.camera(sc, (tgt[0], tgt[1], 150), tgt, up=(0, 1, 0), ortho=13.0)
    A.area(sc, "coax", (tgt[0], tgt[1] - 8, 120), tgt, 40, (1, 0.97, 0.92), 22000)
    A.area(sc, "side", (-60, -60, 60), tgt, 40, (0.9, 0.95, 1), 7000)
    # canal labels: each pulp component in the cut, named by the nearest orifice→apex line
    lab, n = nd.label(Sp[:, :, k] < 0)
    can = {}
    for c in range(1, n + 1):
        ci, cj = np.nonzero(lab == c)
        if len(ci) < 4:
            continue
        q = np.array([origin[0] + step * ci.mean(), origin[1] + step * cj.mean(), zc])
        best = None
        for nm, ap in AP.items():
            o = ORI[nm]
            t = np.clip((zc - o[2]) / (ap[2] - o[2]), 0, 1)
            d = np.linalg.norm((o + (ap - o) * t)[:2] - q[:2])
            if best is None or d < best[0]:
                best = (d, nm)
        key = best[1]
        if key.startswith("MB"):
            key = "MB"
        can.setdefault(key, []).append(q.tolist())
    # MB root: two canals → MB1 (buccal, smaller y) and MB2 (palatal); one → joined
    mbs = sorted(can.pop("MB", []), key=lambda q: q[1])
    can = {k: v[0] for k, v in can.items()}
    if len(mbs) >= 2:
        can["MB_a"], can["MB_b"] = mbs[0], mbs[-1]
    elif mbs:
        can["MB"] = mbs[0]
    labels(sc, cam, name, {"canals": can, "mesial": [tgt[0] + MS * 5.5, tgt[1], zc], "buccal": [tgt[0], tgt[1] - 5.5, zc]})
    A.render(sc, os.path.join(OUT, name + ".png"))


jobs = {
    "p1_sec1": lambda: root_section("p1_sec1", -3.5),
    "p1_sec2": lambda: root_section("p1_sec2", -7.0),
    "p1_sec3": lambda: root_section("p1_sec3", -10.0),
    "p1_buccal": lambda: cleared("p1_buccal", (0, -200, -2.3), (0, 0, -1), 1100, 1700, 23.5),
    "p1_mesial": lambda: cleared("p1_mesial", (MS * 200, 0, -2.3), (0, 0, -1), 1100, 1700, 23.5),
    "p1_occl": lambda: cleared("p1_occl", (0, 0.01, 200), (0, 1, 0), 1100, 1100, 14.0),
    "p1_floor": lambda: floor_section("p1_floor", 1100, 1100),
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    fn()
json.dump({"z_floor": float(Z_FLOOR), "z_roof": float(Z_ROOF)}, open(os.path.join(OUT, "p1_meta.json"), "w"))
