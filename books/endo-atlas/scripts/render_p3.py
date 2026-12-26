"""
Endodontic Atlas · page 3 plates: shaping the curved mesiobuccal canal of a mandibular first molar
(GIDPTD, Universitat de València, CC BY 4.0). Cleared tooth (index-matched transparent specimen look),
buccal view, crown up; instruments follow the real canal centre line (prep_gidptd.py).

  p3_s1  coronal pre-flaring (orifice shaper)
  p3_s2  negotiation and working length: #10 K-file, silicone stop at the reference cusp
  p3_s3  glide path: #15 → #20 K-file to working length
  p3_s4  NiTi rotary shaping to working length (example 25/.06)
  p3_s5  final shape (blue) over the original canal (red): continuous taper, foramen kept in place
  p3_s6  error to avoid: apical transportation (straightened apical preparation)
Usage: python render_p3.py <l36Dir> <outDir> [--scale 1] [--samples 96] [--only p3_s1,...]
"""
import json
import os
import sys

import bpy  # noqa: I001
import numpy as np
from mathutils import Vector
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import atlas_scene as A  # noqa: E402
from instruments import handle_iso, latch, resample, stop, sweep_file, tube_sdf  # noqa: E402
from materials_clinical import mat_cleared, mat_dyed_pulp, mat_plastic, mat_rubber, mat_steel  # noqa: E402
from voxel import sdf_mesh  # noqa: E402

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)

d = np.load(os.path.join(DIR, "l36.npz"))
meta = json.load(open(os.path.join(DIR, "l36.json")))
SDF, dentin, canal, o, st = d["sdf"], d["dentin"], d["canal"], d["origin"], float(d["step"])
shape = SDF.shape
xs, ys, zs = [o[k] + st * np.arange(shape[k]) for k in range(3)]
mb = np.array(meta["centerlines"]["MB"])  # coronal → apical
dt = nd.distance_transform_edt(canal) * st

# orifice: first point (going apically) where the canal is narrower than 0.55 mm radius, below z = 1.5
from voxel import sample  # noqa: E402

rad = sample(dt, o, st, mb)
cand = np.nonzero((rad < 0.55) & (mb[:, 2] < 1.5))[0]
i_or = int(cand[0]) if len(cand) else len(mb) // 3
# apical foramen: extend the centre line to the root surface along its apical tangent
tan = mb[-1] - mb[-12]
tan /= np.linalg.norm(tan)
ext = [mb[-1]]
for k in range(1, 200):
    q = mb[-1] + tan * 0.05 * k
    if sample(SDF, o, st, q[None])[0] > 0:
        break
    ext.append(q)
FORAMEN = ext[-1]
canal_path = np.concatenate([mb[i_or:], np.array(ext[1:])]) if len(ext) > 1 else mb[i_or:]
apical = resample(canal_path[::-1], 0.02)  # foramen → orifice
WL_SHORT = 0.75  # mm short of the foramen (Ricucci & Langeland 1998: 0.5–1 mm)
s_ap = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(apical, axis=0), axis=1))])
WL_PT = apical[np.searchsorted(s_ap, WL_SHORT)]
work = apical[s_ap >= WL_SHORT]  # WL point → orifice
coronal_ext = mb[:i_or][::-1]  # orifice → chamber/access (continues the path out of the tooth)
L_canal = s_ap[-1]
print("orifice z", round(float(mb[i_or][2]), 2), "foramen", np.round(FORAMEN, 2), "canal length", round(float(L_canal), 2), flush=True)

# reference point: the mesiobuccal cusp tip (highest dentin point with x>0, y<0)
top = np.argwhere(dentin[:, :, -int(3.0 / st):])
pts = o + (top + np.array([0, 0, shape[2] - int(3.0 / st)])) * st
mbq = pts[(pts[:, 0] > 0.5) & (pts[:, 1] < -0.5)]
REF = mbq[np.argmax(mbq[:, 2])]
canal_sdf = nd.gaussian_filter(np.where(canal, -dt, nd.distance_transform_edt(~canal) * st).astype(np.float32), 1.0)


def path_from_wl(depth_from_wl=0.0):
    """instrument path: tip at (WL + depth_from_wl toward the orifice) → orifice → out through the access"""
    w = work[np.searchsorted(np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(work, axis=0), axis=1))]), depth_from_wl):]
    return np.concatenate([w, coronal_ext[1:]])


def prepared(tip_d, taper, upto=None, path=None, rmax=0.62):
    """SDF of a preparation of size tip_d / taper from the WL (or from depth upto) along path"""
    p = resample(path if path is not None else np.concatenate([work, coronal_ext[1:]]), 0.02)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    r = np.minimum(tip_d / 2 + taper / 2 * s, rmax)
    if upto is not None:
        keep = s >= upto
        p, r = p[keep], np.minimum(r[keep], 0.25 + (s[keep] - upto) * 0.06)
    return tube_sdf(p, r, o, st, shape)


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)


def tooth(sc, S_prep=None):
    s = SDF if S_prep is None else np.maximum(SDF, -S_prep)
    me = sdf_mesh("tooth", s, o, st)
    me.materials.append(mat_cleared("cleared", (1.0, 0.88, 0.70, 1), 0.10))
    ob = bpy.data.objects.new("tooth", me)
    sc.collection.objects.link(ob)


def canal_dye(sc, S, name="canal", color=(0.78, 0.05, 0.07, 1)):
    me = sdf_mesh(name, S, o, st)
    me.materials.append(mat_dyed_pulp(name + "M", color))
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)


def camera_mesial_root(sc):
    # whole tooth (apex −13.5) up to the instrument handle (21 mm file: 16 mm blade + ~5 mm shank)
    tgt = Vector((float(mb[i_or][0] + FORAMEN[0]) / 2 - 1.0, 0.0, 3.8))
    cam = A.camera(sc, tgt + Vector((0, -200, 0)), tgt, up=(0, 0, 1), ortho=36.5)
    A.print_rig(sc, tgt, 90)
    return cam


def anchors(name, sc, cam, extra=None):
    pts = {"WL": WL_PT.tolist(), "foramen": FORAMEN.tolist(), "orifice": mb[i_or].tolist(), "ref": REF.tolist()}
    pts.update(extra or {})
    json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y],
               "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}},
              open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def hand_file(name, iso, depth_from_wl=0.0, with_stop=True):
    path = path_from_wl(depth_from_wl)
    ob, end, dirn, p, s = sweep_file(name, path, iso / 100.0, 0.02, mat_steel(name + "S", rough=0.16), kind="K", shank_len=5)
    handle_iso(name + "H", end, dirn, iso, mat_plastic)
    if with_stop:
        # stop on the shaft where the shaft crosses the reference plane (height of the reference cusp)
        k = int(np.argmin(np.abs(p[:, 2] - REF[2])))
        stop(name + "Stop", p[k], dirn, mat_rubber("stop", (0.85, 0.15, 0.1, 1)))
    return ob


def rotary(name, tip_d, taper, depth_from_wl=0.0, shank=6):
    path = path_from_wl(depth_from_wl)
    ob, end, dirn, p, s = sweep_file(name, path, tip_d, taper, mat_steel(name + "S", (0.72, 0.7, 0.66, 1), 0.2), kind="NiTi", pitch=2.2, flutes=2, shank_len=shank)
    latch(name + "L", end, dirn, mat_steel(name + "Sh", (0.85, 0.75, 0.45, 1), 0.3))
    return ob


ORIG = canal_sdf


def stage(name, S_prep, instr=None, dye=None, blue=None):
    sc = fresh(900, 1400)
    tooth(sc, S_prep)
    canal_dye(sc, ORIG if dye is None else dye)
    if blue is not None:  # prepared space dyed blue; original canal (red) shows only where the shape missed it
        canal_dye(sc, blue, "prep", (0.10, 0.38, 0.85, 1))
    if instr:
        instr()
    cam = camera_mesial_root(sc)
    anchors(name, sc, cam)
    A.render(sc, os.path.join(OUT, name + ".png"))


s1 = prepared(0.25, 0.08, upto=L_canal * 0.62)
s3 = np.minimum(prepared(0.20, 0.02), ORIG)
s4 = np.minimum(prepared(0.25, 0.06), ORIG)
# transportation: the apical third prepared along a straight chord (instrument straightening) → zip
chord = np.concatenate([np.linspace(work[0] + np.array([-0.35, 0, 0.05]), work[len(work) // 3], 40), work[len(work) // 3:], coronal_ext[1:]])
s6 = np.minimum(prepared(0.40, 0.06, path=chord), ORIG)

jobs = {
    "p3_s1": lambda: stage("p3_s1", np.minimum(s1, ORIG), lambda: rotary("orificeShaper", 0.25, 0.08, L_canal * 0.62, shank=1.5)),
    "p3_s2": lambda: stage("p3_s2", None, lambda: hand_file("k10", 10)),
    "p3_s3": lambda: stage("p3_s3", s3, lambda: hand_file("k20", 20)),
    "p3_s4": lambda: stage("p3_s4", s4, lambda: rotary("niti25", 0.25, 0.06)),
    "p3_s5": lambda: stage("p3_s5", s4, None, ORIG, s4),
    "p3_s6": lambda: stage("p3_s6", s6, None, ORIG, s6),
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    fn()
