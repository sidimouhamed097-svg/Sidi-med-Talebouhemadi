"""ENDODONTİ KLİNİK ATLASI · book · Chapter 9 plates (ledge): original 3D in the transparent resin training block of
render_loop.py (same curved canal: 9 mm straight, 35° curve R 6 mm, 4.5 mm straight; red dye in the canal space).
The 6-step visual sequence of the book (normal → error → complication → detection → solution → evaluation):

  lg_1  normal: precurved #10 K-file follows the curve to the working length (stop on the reference)
  lg_2  error: a straight, stiffer #25 file is forced; it cuts straight into the outer wall at the start of the curve
  lg_3  complication: ledge (blind recess on the outer wall); the original canal below stays narrow and unshaped
  lg_4  detection: the file stops 1.6 mm short (stop above the reference), tip on the ledge floor
  lg_5  solution: #10 K-file, sharp 45° bend of the last 2 mm, tip turned to the INNER wall, slips past the ledge
  lg_6  evaluation: file at full length in the original canal; ledge reduced and blended (small-amplitude filing)
  lg_w  wrong: precurve turned toward the ledge (outer wall) → the tip re-enters the ledge every time

python render_ch9.py <outDir> [--samples 128] [--scale 1] [--only a,b]
"""
import math
import os
import sys

args = sys.argv[1:]
OUT = args[0]
ONLY = args[args.index("--only") + 1] if "--only" in args else None
rest, skip = [], False
for a in args[1:]:
    if skip:
        skip = False
        continue
    if a == "--only":
        skip = True
        continue
    rest.append(a)
sys.argv = [sys.argv[0], OUT, "--only", "none"] + rest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_loop as L  # noqa: E402

import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from instruments import resample, stop, sweep_file  # noqa: E402
from materials_clinical import mat_plastic  # noqa: E402

A = L.A
S_LEDGE = 8.6          # arc length where the stiff file leaves the canal (just above the curve)
LEDGE_LEN = 2.2        # depth of the ledge recess
WL = L.CS[-1] - 0.5    # working length (arc length from the block top)
P0, T0 = L.at(S_LEDGE)
LDIR = np.array([-0.2, 0.0, -1.0]) / np.linalg.norm([-0.2, 0.0, -1.0])  # stiff file straightens: cuts into the OUTER wall
LEDGE_END = P0 + LDIR * LEDGE_LEN


def canal_r(s, shaped_to):
    """shaped (.04 from 0.25 mm) coronal to `shaped_to`; below: the original narrow canal (Ø ≈ 0.2 mm)"""
    r = L.canal_r(s)
    return r if s <= shaped_to else min(r, 0.1 + 0.004 * (L.CS[-1] - s))


def canal_path_to(s):
    return L.CP[L.CS <= s]


def ledge_tube(length, blunt=True):
    """recess cut by the stiff file: continues the shaped taper (Ø≈0.6 → 0.45 mm) along LDIR, blunt floor"""
    n = max(int(length / 0.02), 3)
    path = np.array([P0 + LDIR * t for t in np.linspace(-0.04, length, n)])
    r0 = L.canal_r(S_LEDGE)
    rf = lambda s: max(r0 - 0.03 * s, 0.19)  # noqa: E731
    L.tube("ledge", path, rf, L.mat_dye(), m=36, caps=True)


def k_file(name, tip_path, iso=10, stop_at=None):
    """hand K-file along tip_path (tip → coronal), ISO tip, .02 taper; optional silicone stop at a point on the shaft"""
    p = np.asarray(tip_path, float)
    col = {10: (0.6, 0.35, 0.75, 1), 15: (0.95, 0.95, 0.95, 1), 25: (0.9, 0.2, 0.2, 1)}[iso]
    ob, end, d, pp, ss = sweep_file(name, p, iso / 100.0, 0.02, L.mat_metal3(name + "s", "steel"), kind="K")
    L.tube(name + "H", [end, end + d * 10.0], lambda s: 1.5, mat_plastic(name + "H", col), m=40)
    if stop_at is not None:
        stop(name + "st", stop_at, d, mat_plastic(name + "stM", (0.95, 0.55, 0.15, 1)))


def file_along_canal(s_tip):
    """canal path from the tip (arc length s_tip) up to the block top, then straight up"""
    seg = canal_path_to(s_tip)[::-1]
    return np.vstack([seg, seg[-1] + np.array([0, 0, 1.0]) * np.linspace(0.05, 6, 30)[:, None]])


def file_in_ledge(depth=LEDGE_LEN, hook=None):
    """straight file in the ledge: tip at the ledge floor, shaft up the shaped canal"""
    tip = P0 + LDIR * (depth - 0.02)
    seg = [tip + (np.asarray(hook) if hook is not None else 0) * 0, tip]
    up = canal_path_to(S_LEDGE)[::-1]
    path = np.vstack([[tip + np.asarray(hook)] if hook is not None else [tip], [tip], [P0], up[1:],
                      up[-1] + np.array([0, 0, 1.0]) * np.linspace(0.05, 6, 30)[:, None]])
    return resample(path, 0.02)


def bent_tip_path(s_tip, bend_mm=2.0):
    """precurved file in the original canal: the canal itself bends toward +x (inner wall side)"""
    return file_along_canal(s_tip)


def scene(name, shaped_to, ledge_len=None, files=(), ortho=7.0, tgt=None, view=(0.05, -1.0, 0.12), w=1100, h=1400, pts=None):
    sc = L.fresh(w, h)
    sc.render.film_transparent = False
    m, nt, b = L._mat("backdrop")
    b.inputs["Base Color"].default_value = (0.9, 0.91, 0.93, 1)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 0.55
    v = np.array(view, float); v /= np.linalg.norm(v)
    bk = L.box("bd", (-v * 30).tolist(), (300, 300, 0.5), m, bevel=0)
    bk.rotation_euler = Vector(v.tolist()).to_track_quat("Z", "Y").to_euler()
    L.box("block", (0, 0, 0.5), (10, 8, 19), L.mat_glass())
    L.tube("canal", L.CP, lambda s: canal_r(s, shaped_to), L.mat_dye(), m=40)
    if ledge_len:
        ledge_tube(ledge_len, blunt=ledge_len > 0.8)
    for f in files:
        f()
    tgt = tgt if tgt is not None else (P0 + np.array([0.5, 0, -1.6])).tolist()
    cam = A.camera(sc, Vector(tgt) + Vector(v.tolist()) * 160, Vector(tgt), up=(0, 0, 1), ortho=ortho)
    L.rig(sc, tgt, 50, 0.9)
    p = {"ledge": (P0 + LDIR * (ledge_len or LEDGE_LEN) * 0.7 + np.array([-0.18, 0, 0])).tolist(),
         "canal": L.at(11.2)[0].tolist(), "shaft": L.at(7.2)[0].tolist(), "curve": L.at(10.3)[0].tolist(), "ref": L.CANAL_TOP.tolist(),
         "wl": L.at(WL)[0].tolist(), "inner": (L.at(10.6)[0] + np.array([0.3, 0, 0])).tolist(), "outer": (P0 + LDIR * 1.2 + np.array([-0.3, 0, 0])).tolist(),
         "orig": L.at(10.4)[0].tolist(), "floor": (P0 + LDIR * (ledge_len or LEDGE_LEN)).tolist()}
    p.update(pts or {})
    L.save(sc, cam, name, p, {"ledge_len": ledge_len, "shaped_to": shaped_to})
    L.go(sc, name)


TOP = L.CANAL_TOP
JOBS = {
    "lg_1": lambda: scene("lg_1", 4.0, files=[lambda: k_file("f10", file_along_canal(WL), 10, stop_at=TOP)], ortho=21,
                          tgt=(1.4, 0, 1.6), w=1000, h=1500),
    "lg_2": lambda: scene("lg_2", S_LEDGE, ledge_len=0.8, files=[lambda: k_file("f25", file_in_ledge(0.8), 25)],
                          pts={"tip": (P0 + LDIR * 0.78).tolist()}),
    "lg_3": lambda: scene("lg_3", S_LEDGE, ledge_len=LEDGE_LEN),
    "lg_4": lambda: scene("lg_4", S_LEDGE, ledge_len=LEDGE_LEN, ortho=21, tgt=(1.4, 0, 1.6), w=1000, h=1500,
                          files=[lambda: k_file("f25", file_in_ledge(), 25, stop_at=TOP + np.array([0, 0, (WL - S_LEDGE - LEDGE_LEN)]))],
                          pts={"stopgap": (TOP + np.array([0, 0, 0.8])).tolist()}),
    "lg_5": lambda: scene("lg_5", S_LEDGE, ledge_len=LEDGE_LEN, files=[lambda: k_file("f10", file_along_canal(11.0), 10)],
                          pts={"tip": L.at(10.95)[0].tolist()}),
    "lg_6": lambda: scene("lg_6", WL, ledge_len=None, files=[lambda: k_file("f15", file_along_canal(WL), 15)],
                          ortho=7.0, tgt=(P0 + np.array([0.5, 0, -1.6])).tolist(), pts={"tip": L.at(WL)[0].tolist()}),
    "lg_w": lambda: scene("lg_w", S_LEDGE, ledge_len=LEDGE_LEN,
                          files=[lambda: k_file("f10", file_in_ledge(LEDGE_LEN, hook=np.array([-0.3, 0, -0.08])), 10)],
                          pts={"tip": (LEDGE_END + np.array([-0.15, 0, 0])).tolist()}),
}
for nm, fn in JOBS.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
