"""ENDODONTİ KLİNİK ATLASI · v3 · instrument plates (v3 anisotropic brushed steel / NiTi / tungsten-carbide metals, studio light), to scale (1 mm grid on the page):

  v3_tools_access  ISO 014 round carbide bur (FG) · safety-tip tapered carbide bur · DG-16 type explorer
  v3_tools_shape   K-file #10 · K-file #15 (ISO 3630-1: tip Ø = size/100 mm, taper .02, 16 mm blade)
                   · NiTi rotary 25/.06 (latch-type shank)

Each instrument lies along +x with its working tip at the right. python render3_tools.py <outDir> [--samples 96]
"""
import json
import os
import sys

args = sys.argv[1:]
OUT = args[0]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import atlas_scene as A  # noqa: E402
from instruments import (explorer_dg16, hand_handle, ra_shank, round_bur, safety_tip_bur,  # noqa: E402
                         stop_disc, sweep_file)
from materials_clinical import mat_plastic, mat_rubber  # noqa: E402
from tissue3 import mat_metal3, studio_world  # noqa: E402


def mat_steel(name, col=None, rough=None):
    return mat_metal3(name, "niti" if col else "steel")


def mat_carbide():
    return mat_metal3("cb", "carbide")

PX_PER_MM = 56.0  # 2240 px for 40 mm → ≥ 400 dpi at the printed width


def plate(name, build, width_mm=40.0, height_mm=13.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(width_mm * PX_PER_MM), int(height_mm * PX_PER_MM), SAMPLES)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.exposure = -0.2
    studio_world(sc, 0.8)
    pts = build()
    t = Vector((-width_mm / 2 + 2.0, 0, 0))
    cam = A.camera(sc, t + Vector((0, -200, 0)), t, up=(0, 0, 1), ortho=width_mm)
    A.area(sc, "key", t + Vector((-40, -70, 60)), t, 60, (1, 0.97, 0.92), 9000)
    A.area(sc, "fill", t + Vector((40, -80, -30)), t, 80, (0.9, 0.95, 1), 3000)
    A.area(sc, "rim", t + Vector((0, 60, 70)), t, 50, (0.9, 0.95, 1), 7000)
    json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y], "px_per_mm": PX_PER_MM,
               "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}},
              open(os.path.join(OUT, name + ".json"), "w"), indent=1)
    A.render(sc, os.path.join(OUT, name + ".png"))


X = (-1.0, 0.0, 0.0)  # tip at x = 0, the instrument runs toward −x


def access():
    st, cb = mat_steel("st", rough=0.15), mat_carbide()
    round_bur("rb", (0, 0, 4.0), X, cb, st)
    safety_tip_bur("sb", (0, 0, 0.0), X, cb, st)
    explorer_dg16("ex", (0, 0, -4.6), X, st, bend=(0.0, 0.0, 0.003))
    return {"rb_head": [-0.7, 0, 4.7], "rb_shank": [-12, 0, 4.8], "sb_tip": [0, 0, 0.6], "sb_head": [-5, 0, 0.7],
            "ex_tip": [0, 0, -4.55], "ex_shaft": [-14, 0, -4.2]}


def shaping():
    st, ni = mat_steel("st", rough=0.18), mat_steel("ni", (0.74, 0.72, 0.68, 1), 0.24)

    def line(z, L=21.0):
        return np.stack([np.linspace(0, -L, 500), np.zeros(500), np.full(500, z)], 1)

    out = {}
    for iso, z in ((10, 5.5), (15, 0.5)):
        ob, end, dirn, p, s = sweep_file(f"k{iso}", line(z), iso / 100.0, 0.02, st, kind="K", shank_len=5, pitch=0.9)
        hand_handle(f"h{iso}", end, dirn, iso, mat_plastic)
        stop_disc(f"s{iso}", p[np.argmin(np.abs(s - 19.0))], dirn, mat_rubber(f"r{iso}", (0.86, 0.16, 0.1, 1)))
        out[f"k{iso}_tip"] = [0, 0, z + 0.1]
        out[f"k{iso}_blade"] = [-8, 0, z + 0.3]
        out[f"k{iso}_handle"] = [float(end[0]) - 6, 0, z + 1.6]
    ob, end, dirn, p, s = sweep_file("n25", line(-4.5, 25.0), 0.25, 0.06, ni, kind="NiTi", shank_len=1, pitch=2.2, flutes=2)
    ra_shank("ra", end, dirn, st, None, rings=((0.8, 0.08, 0.08, 1),), mat_fn=mat_plastic)
    out.update({"n_tip": [0, 0, -4.35], "n_blade": [-9, 0, -3.9], "n_shank": [float(end[0]) - 6, 0, -3.4]})
    return out


for nm, fn, w, hh in (("v3_tools_access", access, 40.0, 13.0), ("v3_tools_shape", shaping, 44.0, 17.0)):
    if "--only" in args and nm not in args[args.index("--only") + 1]:
        continue
    print("job", nm, flush=True)
    plate(nm, fn, w, hh)
