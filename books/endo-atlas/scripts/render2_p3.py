"""ENDODONTİ KLİNİK ATLASI · v2 · page 3 plates: shaping the mesiobuccal canal of a mandibular molar
(GIDPTD, Universitat de València, CC BY 4.0). Each step is shown with a different kind of image so the steps
read apart at a glance:

  v2p3_s1  coronal flaring — ghost view of the coronal half, orifice shaper 25/.08 in the coronal two thirds
  v2p3_s2  working length — simulated periapical radiograph with a #10 K-file at WL (computed from the model)
  v2p3_s3  glide path — apical-third close-up, #15 K-file at WL
  v2p3_s4  NiTi shaping — middle-third close-up, 25/.06 rotary file (flutes visible)
  v2p3_s5  final shape — cross-sections at 3 levels: original canal (red) vs prepared outline (blue)
  v2p3_s6  error: apical transportation — apical close-up, prepared (blue) vs untouched original canal (red)

Ghost views are two passes with one camera (<name>_t tooth surface, <name>_p canal + instruments) blended on the
page. python render2_p3.py <l36Dir> <outDir> [--samples 96] [--scale 1] [--only a,b]
"""
import json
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
import render_p3 as P  # noqa: E402  (canal path, WL, foramen, preparation fields; runs no jobs)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

import atlas_scene as A  # noqa: E402
from instruments import hand_handle, ra_shank, resample, stop_disc, sweep_file, tube_sdf  # noqa: E402
from materials_clinical import mat_dyed_pulp, mat_plastic, mat_rubber, mat_steel, mat_surface  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

o, st, SDF, ORIG = P.o, P.st, P.SDF, P.ORIG
TOP = float(o[2] + st * np.nonzero(P.dentin.any((0, 1)))[0].max())
CEJ = TOP - 7.5


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.exposure = 0.4
    return sc


def rig(sc, tgt, d=80.0):
    t = Vector(tgt)
    A.area(sc, "key", t + Vector((-0.8, -0.55, 0.35)) * d, t, d * 0.45, (1.0, 0.96, 0.9), 13000)
    A.area(sc, "fill", t + Vector((0.85, -0.45, -0.1)) * d, t, d * 0.8, (0.88, 0.94, 1.0), 3500)
    A.area(sc, "rim", t + Vector((0.3, 0.9, 0.45)) * d, t, d * 0.3, (0.9, 0.95, 1.0), 8000)


def surface_col(p):
    """crown enamel (glossy ivory) above the CEJ, root cementum (matte) below; 0.8 mm blend"""
    w = np.clip((p[:, 2] - CEJ) / 0.8 + 0.5, 0, 1)[:, None]
    c = np.array([0.84, 0.72, 0.52]) * (1 - w) + np.array([0.90, 0.87, 0.78]) * w
    return np.concatenate([c * (1 + np.random.default_rng(4).normal(0, 0.006, (len(p), 1))), 0.15 + 0.8 * w], 1)


def k_file(iso, depth=0.0):
    path = P.path_from_wl(depth)
    ob, end, dirn, p, s = sweep_file(f"k{iso}", path, iso / 100.0, 0.02, mat_steel("kS", rough=0.15), kind="K", shank_len=5, pitch=0.9)
    hand_handle(f"h{iso}", end, dirn, iso, mat_plastic)
    k = int(np.argmin(np.abs(p[:, 2] - P.REF[2])))
    stop_disc("stop", p[k], dirn, mat_rubber("stopM", (0.86, 0.16, 0.1, 1)))
    return path


def niti(tip, taper, depth=0.0, shank=6.0, ring=(0.8, 0.08, 0.08, 1)):
    path = P.path_from_wl(depth)
    ob, end, dirn, p, s = sweep_file("niti", path, tip, taper, mat_steel("niS", (0.74, 0.72, 0.68, 1), 0.22), kind="NiTi",
                                     pitch=2.2, flutes=2, shank_len=1.0)
    ra_shank("ra", end, dirn, mat_steel("raS", rough=0.2), None, rings=(ring,), mat_fn=mat_plastic)
    return path


def ghost(name, solid_prep, inner, instr, cam_tgt, ortho, w, h, extra_pts=None):
    """solid_prep: removal SDF for the tooth (None = intact); inner: list of (sdf, colour) shown inside"""
    tgt = Vector(cam_tgt)
    for part in ("t", "p", "i") if instr else ("t", "p"):
        sc = fresh(w, h)
        if part == "t":
            s = SDF if solid_prep is None else np.maximum(SDF, -solid_prep)
            me = sdf_mesh("tooth", s, o, st, surface_col)
            me.materials.append(mat_surface("toothS", 0.12))
            ob = bpy.data.objects.new("tooth", me)
            ob.shadow_terminator_geometry_offset = 0.6
            sc.collection.objects.link(ob)
        elif part == "i":
            instr()
        else:
            for i, (sd, col) in enumerate(inner):
                me = sdf_mesh(f"in{i}", sd, o, st)
                me.materials.append(mat_dyed_pulp(f"dye{i}", col))
                sc.collection.objects.link(bpy.data.objects.new(f"in{i}", me))
        cam = A.camera(sc, tgt + Vector((0, -200, 0)), tgt, up=(0, 0, 1), ortho=ortho)
        rig(sc, tgt)
        if part == "t":
            pts = {"WL": P.WL_PT.tolist(), "foramen": P.FORAMEN.tolist(), "orifice": P.mb[P.i_or].tolist(), "ref": P.REF.tolist()}
            pts.update(extra_pts or {})
            json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y],
                       "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}},
                      open(os.path.join(OUT, name + ".json"), "w"), indent=1)
        A.render(sc, os.path.join(OUT, f"{name}_{part}.png"))


RED, BLUE = (0.66, 0.04, 0.06, 1), (0.08, 0.36, 0.86, 1)
L = P.L_canal
at = lambda f: P.apical[np.searchsorted(P.s_ap, f * L)]  # point at fraction f of the canal length from the foramen  # noqa: E731


def s2_radiograph():
    import drr
    from PIL import Image

    path = resample(P.path_from_wl(0.0), 0.02)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    r = np.where(s < 16.0, 0.05 + 0.01 * s, 0.21)  # #10: Ø0.10 at the tip, .02 taper over 16 mm
    metal = tube_sdf(path, r, o, st, SDF.shape, band=0.6) < 0
    kc = int(round((CEJ - o[2]) / st))
    kt = int(round((TOP - o[2]) / st))
    tooth = P.dentin | P.canal
    mu = drr.mu_volume(tooth, drr.enamel_shell(tooth, st, kc, kt), P.canal, metal)
    Lp = drr.project(mu, st, 0.0)
    im = drr.sensor(Lp, 48, st)
    Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, "v2p3_s2.png"), dpi=(300, 300))
    # anchors in the radiograph's pixel frame (rows = z from the top, columns = x; 2.5 mm pad)
    pad = 2.5 * 48

    def px(q):
        return [float((q[0] - o[0]) / st * (48 * st) + pad), float((o[2] + st * (SDF.shape[2] - 1) - q[2]) / st * (48 * st) + pad)]

    json.dump({"size": [im.shape[1], im.shape[0]], "anchors": {"WL": px(P.WL_PT), "foramen": px(P.FORAMEN), "ref": px(P.REF),
                                                                "orifice": px(P.mb[P.i_or])}},
              open(os.path.join(OUT, "v2p3_s2.json"), "w"), indent=1)


def s5_sections():
    """perpendicular cuts of the canal at 1.5, 4.5 and 7.5 mm from the WL: dentin, original canal, prepared outline"""
    from PIL import Image, ImageDraw
    from skimage.measure import find_contours

    P4 = P.s4  # final shape (25/.06) ∪ original
    work = resample(P.work, 0.02)
    sw = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(work, axis=0), axis=1))])
    px_mm, R = 120, 2.6  # 120 px/mm (≈ 3 × 300 dpi at 1:1 … printed at ~25 mm per panel)
    n = int(2 * R * px_mm)
    tiles = []
    for d in (7.5, 4.5, 1.5):
        i = int(np.searchsorted(sw, d))
        c = work[i]
        t = work[min(i + 5, len(work) - 1)] - work[max(i - 5, 0)]
        t /= np.linalg.norm(t)
        a = np.cross(t, [0, 1.0, 0]); a /= np.linalg.norm(a)
        b = np.cross(t, a)
        u = np.linspace(-R, R, n)
        U, V = np.meshgrid(u, u, indexing="xy")
        q = c + U[..., None] * a + V[..., None] * b
        flat = q.reshape(-1, 3)
        sd_t = sample(SDF, o, st, flat).reshape(n, n)
        sd_o = sample(ORIG, o, st, flat).reshape(n, n)
        sd_p = sample(P4, o, st, flat).reshape(n, n)
        img = np.zeros((n, n, 4), np.uint8)
        lab, _ = nd.label(sd_t < 0)  # keep only the root that holds this canal
        dent = lab == lab[n // 2, n // 2] if lab[n // 2, n // 2] else sd_t < 0
        lo, _ = nd.label(sd_o < 0)
        lc = lo[n // 2 - 3:n // 2 + 4, n // 2 - 3:n // 2 + 4].max()
        sd_o = np.where(lo == lc, sd_o, 1.0)
        lp, _ = nd.label(sd_p < 0)
        sd_p = np.where(lp == lp[n // 2 - 3:n // 2 + 4, n // 2 - 3:n // 2 + 4].max(), sd_p, 1.0)
        base = np.array([222, 200, 160])
        img[dent, :3] = base
        img[dent, 3] = 255
        rim = dent & (sd_t > -0.12)
        img[rim, :3] = [190, 160, 112]
        can = sd_o < 0
        img[can, :3] = [168, 14, 20]
        img[can, 3] = 255
        pim = Image.fromarray(img, "RGBA")
        dr = ImageDraw.Draw(pim)
        for cont in find_contours(sd_p, 0.0):
            dr.line([(float(x), float(y)) for y, x in cont], fill=(22, 92, 220, 255), width=6)
        tiles.append((d, pim))
    out = Image.new("RGBA", (2 * n + 60, 2 * n + 60), (0, 0, 0, 0))  # 2 × 2: 7.5 | 4.5 / 1.5 | (legend)
    for k, (_, t) in enumerate(tiles):
        out.alpha_composite(t, ((k % 2) * (n + 60), (k // 2) * (n + 60)))
    out.save(os.path.join(OUT, "v2p3_s5.png"), dpi=(300, 300))
    json.dump({"levels_mm_from_WL": [d for d, _ in tiles], "tile_px": n, "gap_px": 60, "px_per_mm": px_mm},
              open(os.path.join(OUT, "v2p3_s5.json"), "w"))


cor = P.mb[P.i_or]
PR6 = P.prepared(0.40, 0.06, path=P.chord)  # the straightened preparation alone (blue)
mid = at(0.5)
api = at(0.18)
jobs = {
    "v2p3_s1": lambda: ghost("v2p3_s1", np.minimum(P.s1, ORIG), [(np.minimum(P.s1, ORIG), RED)],
                             lambda: niti(0.25, 0.08, L * 0.62, ring=(0.9, 0.9, 0.9, 1)),
                             (cor[0], 0, cor[2] + 1.5), 13.0, 1000, 1300),
    "v2p3_s2": s2_radiograph,
    "v2p3_s3": lambda: ghost("v2p3_s3", P.s3, [(P.s3, RED)], lambda: k_file(15),
                             (api[0], 0, api[2] + 1.5), 10.0, 1000, 1300),
    "v2p3_s4": lambda: ghost("v2p3_s4", P.s4, [(P.s4, RED)], lambda: niti(0.25, 0.06),
                             (mid[0], 0, mid[2]), 11.0, 1000, 1300),
    "v2p3_s5": s5_sections,
    "v2p3_s6": lambda: ghost("v2p3_s6", P.s6, [(PR6, BLUE), (np.maximum(ORIG, -PR6 + 0.03), RED)], None,
                             (api[0], 0, api[2] + 1.5), 10.0, 1000, 1300),
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
