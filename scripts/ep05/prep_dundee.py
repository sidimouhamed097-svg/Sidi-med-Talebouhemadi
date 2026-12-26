"""
Ep05 · prepare the licensed anatomical tooth models for the Blender pipeline.

Source: University of Dundee, School of Dentistry (Sketchfab @DundeeDental), each model licensed
CC Attribution 4.0 (see studio3d/models/dundee/ATTRIBUTION.md). The GLBs are joined, welded, oriented
into the pipeline's tooth frame (Blender: +Z occlusal, +X distal for a RIGHT-side tooth, -Y buccal),
scaled to real crown widths (1 unit = 11 mm), vertex-painted (enamel / cervical / root), and written
as PLY meshes under the same names the procedural exporter used, so render.py needs no new paths.

Usage: python scripts/ep05/prep_dundee.py <glbDir> <proceduralMeshDir> <outDir> [--look <dir>]
"""
import json
import math
import os
import shutil
import sys

import bpy  # noqa: I001 (bpy must load before bmesh)
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

args = sys.argv[1:]
GLB, PROC, OUT = args[0], args[1], args[2]
LOOK = args[args.index("--look") + 1] if "--look" in args else None
os.makedirs(OUT, exist_ok=True)

# the shared tooth-preparation tools (studio3d library)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio3d", "blender"))
import teeth  # noqa: E402
from teeth import *  # noqa: E402,F401,F403

teeth.CFG.update(glb=GLB, out=OUT)

# id: (glb file, crown MD width in units, crown height mm, root/enamel colours, top height (matches
# the HUD pins), orientation fixes [turn° about the long axis, flip up/down], target faces)
T = {
    "A": ("t71.glb", 0.38, 5.0, False, 0.45, [0, 0], 60000),
    "B": ("t72.glb", 0.39, 5.2, False, 0.47, [0, 0], 60000),
    "C": ("t73.glb", 0.46, 6.0, False, 0.60, [0, 0], 70000),
    "D": ("t74.glb", 0.70, 6.0, False, 0.55, [0, 0], 160000),
    "E": ("t75.glb", 0.90, 5.5, False, 0.52, [0, 0], 160000),
    "6": ("t36.glb", 1.02, 7.5, True, 0.72, [0, 0], 120000),
    "P4": ("t34.glb", 0.64, 8.5, True, 0.0, [0, 0], 60000),
    "P5": ("t35.glb", 0.66, 8.0, True, 0.0, [0, 0], 60000),
}
if os.path.exists(os.path.join(GLB, "orient.json")):
    for k, v in json.load(open(os.path.join(GLB, "orient.json"))).items():
        T[k] = T[k][:5] + (v,) + T[k][6:]




# ------------------------------------------------------------------ tooth preparation
MIRROR = {"A": True, "B": True, "C": True, "D": True, "E": True, "6": False, "P4": True, "P5": True}


def prep(k):
    fn, w, ch, perm, top, fl, tg = T[k]
    o = load(fn, tg)
    P = orient(o, fl, w, top)
    F = np.array([list(p.vertices) for p in o.data.polygons if len(p.vertices) == 3])
    quads = [list(p.vertices) for p in o.data.polygons if len(p.vertices) == 4]
    if quads:
        q = np.array(quads)
        F = np.concatenate([F.reshape(-1, 3), q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    bpy.data.objects.remove(o)
    if MIRROR[k]:
        P[:, 0] = -P[:, 0]
        F = F[:, ::-1]
    z = P[:, 2]
    span = z.max() - z.min()
    cr = P[z > z.max() - 0.3 * span]
    s = w / (cr[:, 0].max() - cr[:, 0].min())
    P = P * s
    cr = cr * s
    P[:, 0] -= (cr[:, 0].max() + cr[:, 0].min()) / 2
    P[:, 1] -= (cr[:, 1].max() + cr[:, 1].min()) / 2
    if k in ("P4", "P5"):
        top = 0.02 + ch * U
    P[:, 2] += top - P[:, 2].max()
    cej = top - ch * U
    return P, F.astype(np.int64), cej, perm


# ------------------------------------------------------------------ build everything
def save(name, parts):
    """parts: list of (P, F, C) merged into one PLY"""
    Ps, Fs, Cs, off = [], [], [], 0
    for P, F, C in parts:
        if len(F) == 0:
            continue
        Ps.append(P)
        Fs.append(np.asarray(F) + off)
        Cs.append(C)
        off += len(P)
    write(name, np.concatenate(Ps), np.concatenate(Fs).tolist(), np.concatenate(Cs))


def to3(p):  # Blender (x, y, z) → three.js (x, z, -y)
    return [round(float(p[0]), 4), round(float(p[2]), 4), round(float(-p[1]), 4)]


def main():
    import scipy.ndimage as nd
    for n in ["gum.ply", "gumcut.ply", "bone_0.ply", "bone_1.ply", "placements.json"]:
        shutil.copy(os.path.join(PROC, n), os.path.join(OUT, n))
    R = {k: prep(k) for k in T}
    tops = {k: T[k][4] for k in T}

    # primary teeth, whole and in section (buccal half removed: the cut faces the viewer at -Y)
    for k in "ABCDE":
        P, F, cej, perm = R[k]
        C = tooth_colors(P, cej, perm, tops[k])
        save(f"tooth_{k}", [(P, F, C)])
        if k in "CDE":
            Ph, Fh = half(P, F, 1, 0.0)
            save(f"toothcut_{k}", [(Ph, Fh, tooth_colors(Ph, cej, perm, tops[k])), cap(P, F, 1, 0.0, 0.006, layers(cej, perm))])

    # the first permanent molar: root growth stages (developing root, open apex), whole and in section
    P6, F6, cej6, _ = R["6"]
    Lfull = cej6 - P6[:, 2].min()
    for L in [0.03, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3]:
        if L >= 1.29:
            P, F = P6, F6
        else:
            P, F = clip_below(P6, F6, cej6 - max(0.02, L / 1.3 * Lfull))
        C = tooth_colors(P, cej6, True, tops["6"])
        save(f"m6_{L:.2f}", [(P, F, C)])
        Ph, Fh = half(P, F, 1, 0.0)
        save(f"m6cut_{L:.2f}", [(Ph, Fh, tooth_colors(Ph, cej6, True, tops["6"])), cap(P, F, 1, 0.0, 0.006, layers(cej6, True))])

    # premolar germs under D and E (crowns complete, root formation just starting at ~6 y)
    for k, s in (("P4", 0.95), ("P5", 1.0)):
        P, F, cej, perm = R[k]
        P, F = clip_below(P, F, cej - 0.05)
        save(f"germ_{s:.2f}", [(P, F, tooth_colors(P, cej, True, P[:, 2].max()))])
        Ph, Fh = half(P, F, 1, 0.0)
        save(f"germcut_{s:.2f}", [(Ph, Fh, tooth_colors(Ph, cej, True, P[:, 2].max())), cap(P, F, 1, 0.0, 0.005, layers(cej, True))])

    # ---- occlusal surface of the 6: grooves (closing − surface), pit, skeleton for the HUD tracer
    xs, ys, H, E, D, table, N = occlusal_map(P6, F6, cej6)
    step = xs[1] - xs[0]
    Ds = nd.gaussian_filter(D, 2)
    X, Y = np.meshgrid(xs, ys)
    cen = table & (np.hypot(X, Y) < 0.2)
    j, i = np.unravel_index(np.argmax(np.where(cen, Ds, -1)), D.shape)
    pit = np.array([xs[i], ys[j], H[j, i]])
    groove = table & (Ds > 0.012) & (np.hypot(X, Y) < 0.4)  # not the crown rim
    skel = thin(nd.binary_closing(groove, iterations=2))
    lines = trace(skel)
    fiss = [[to3((xs[c], ys[r], H[r, c])) for (r, c) in (l[::2] + [l[-1]])] for l in lines]
    real6 = {"pit": to3(pit), "fissures": fiss, "top": float(np.nanmax(H)), "cej": float(cej6)}
    json.dump(real6, open(os.path.join(OUT, "real6.json"), "w"))
    if "--ts" in args:
        with open(args[args.index("--ts") + 1], "w") as f:
            f.write("/** Generated by scripts/ep05/prep_dundee.py from the licensed first permanent molar model (University of\n"
                    " * Dundee, CC BY 4.0): the central pit and the groove centre-lines of its occlusal surface, in the tooth's\n"
                    " * three.js frame. */\ntype V3 = [number, number, number];\n")
            f.write(f"export const REAL6 = {{ pit: {json.dumps(real6['pit'])} as V3, top: {real6['top']:.4f}, cej: {real6['cej']:.4f}, "
                    f"fissures: {json.dumps(fiss)} as V3[][] }};\n")
    print("grooves", len(fiss), "pit", real6["pit"], flush=True)

    # ---- plaque in the grooves (4 amounts)
    rng = np.random.default_rng(5)
    nz = nd.gaussian_filter(rng.random(D.shape), 3)
    nz = (nz - nz.min()) / (nz.max() - nz.min())
    for a in (0.25, 0.5, 0.75, 1.0):
        m = table & (Ds > 0.03 * (1.25 - a)) & (nz > 0.25 - 0.2 * a)
        m = nd.binary_opening(m)
        th = (0.45 * D + 0.006) * a * (0.6 + 0.4 * nz)
        save(f"plaque_{a:.2f}", [heightfield(xs, ys, H + th, H - 0.006, m,
                                             lambda P: mix(COL["plaque"], COL["plaque"] * 0.82, rng.random(len(P))))])

    # ---- sealant: flows from the central pit along the grooves (13 stages), filling them flush
    sm = nd.binary_dilation(table & (Ds > 0.02), iterations=1) & table
    G = np.full(D.shape, np.inf)
    G[j, i] = 0
    frontier = np.zeros(D.shape, bool)
    frontier[j, i] = True
    reached = frontier.copy()
    d = 0
    while frontier.any():
        d += 1
        nxt = nd.binary_dilation(frontier) & sm & ~reached
        G[nxt] = d
        reached |= nxt
        frontier = nxt
    Gmax = np.max(G[np.isfinite(G)])
    for n in range(13):
        f = n / 12
        lim = f * Gmax
        m = np.isfinite(G) & (G <= lim)
        if m.sum() < 8:
            m = np.hypot(X - pit[0], Y - pit[1]) < 0.015
        t = sst(0, 7, lim - np.where(np.isfinite(G), G, 1e9))
        top = H + (0.85 * D + 0.004) * np.maximum(t, 0.25)
        save(f"seal_{n:02d}", [heightfield(xs, ys, top, H - 0.01, m, lambda P: np.tile(lin("#f4f6ee"), (len(P), 1)))])

    # ---- caries: buccolingual section through the central pit, lesion growing (7 stages)
    def lesion(c):
        c1 = min(1.0, c / 0.45)
        c2 = max(0.0, (c - 0.45) / 0.55)

        def extra(grid, dist, enamel, col):
            y, z = grid[..., 1], grid[..., 2]
            depth = pit[2] - z
            dy = np.abs(y - pit[1])
            col_ = col.copy()
            if c > 0:
                el = enamel & (depth > -0.03) & (depth < 0.16 * c1)
                hw = 0.014 + 0.28 * np.maximum(0, depth)
                col_ = np.where((el & (dy < hw + 0.03))[..., None], mix(col_, COL["chalk"], 0.7), col_)
                col_ = np.where((el & (dy < hw))[..., None], mix(col_, COL["lesion"], 0.85), col_)
            if c2 > 0:
                colm = enamel[:, np.argmin(np.abs(grid[0, :, 1] - pit[1]))] if False else None
                top = 0.15
                bot = top + 0.2 * c2
                k = np.clip((bot - depth) / (bot - top), 0, 1)
                dl = (~enamel) & (depth > top - 0.02) & (depth < bot)
                hw = (0.04 + 0.12 * c2) * k ** 0.7
                col_ = np.where((dl & (dy < hw + 0.035))[..., None], mix(col_, COL["dentinLesion"], 0.75), col_)
                col_ = np.where((dl & (dy < hw))[..., None], mix(col_, COL["stain"], 0.9), col_)
            return col_
        return extra

    for n in range(7):
        c = n / 6
        Ph, Fh = half(P6, F6, 0, float(pit[0]))
        Ch = tooth_colors(Ph, cej6, True, tops["6"])
        if c > 0:  # dark stain at the pit on the outer surface
            r = np.hypot(Ph[:, 0] - pit[0], Ph[:, 1] - pit[1])
            k = (1 - sst(0.03 + 0.05 * c, 0.06 + 0.08 * c, r)) * sst(pit[2] - 0.03, pit[2] + 0.02, Ph[:, 2]) * (1 - sst(pit[2] + 0.06, pit[2] + 0.12, Ph[:, 2]))
            Ch = mix(Ch, COL["stain"], 0.85 * k * min(1, c / 0.3))
        save(f"caries_{n}", [(Ph, Fh, Ch), cap(P6, F6, 0, float(pit[0]), 0.004, layers(cej6, True, lesion(c)))])


main()
