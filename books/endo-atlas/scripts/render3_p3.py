"""ENDODONTİ KLİNİK ATLASI · v3 · page 3 plates: shaping the mesiobuccal (ribbon) canal of the micro-CT maxillary
first molar (Melbourne Dental School, CC BY 4.0; exported by u26_as_l36.py). v3 tissues and metals; in every 3D step
the dentin removed IN THAT STEP is drawn cyan over the original canal (red). Each step is shown with a different kind of image so the steps
read apart at a glance:

  v3p3_s1  coronal flaring — ghost view of the coronal half, orifice shaper 25/.08 in the coronal two thirds
  v3p3_s2  working length — simulated periapical radiograph with a #10 K-file at WL (computed from the model)
  v3p3_s3  glide path — apical-third close-up, #15 K-file at WL
  v3p3_s4  NiTi shaping — middle-third close-up, 25/.06 rotary file (flutes visible)
  v3p3_s5  final shape — cross-sections at 3 levels: original canal (red) vs prepared outline (blue)
  v3p3_s6  error: apical transportation — apical close-up, prepared (blue) vs untouched original canal (red)

Ghost views are two passes with one camera (<name>_t tooth surface, <name>_p canal + instruments) blended on the
page. python render3_p3.py <l36u dir> (+ env V3_ATLAS=<atlas06 dir>) <outDir> [--samples 96] [--scale 1] [--only a,b]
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
from materials_clinical import mat_dyed_pulp, mat_plastic, mat_rubber  # noqa: E402
from tissue3 import Tooth26, mat_metal3, mat_removed, mat_tooth3, studio_world  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

o, st, SDF, ORIG = P.o, P.st, P.SDF, P.ORIG
# the orifice of the micro-CT MB canal comes from relabel_mel26.py (the page-2 access cavity is open above it, so
# render_p3's radius rule would stop in the cavity): recompute everything that hangs on it, exactly as render_p3 does
_LM = json.load(open(os.path.join(os.environ.get("V3_ATLAS", os.path.join(os.path.dirname(DIR), "atlas06")), "u26.json")))
_zor = float(_LM["orifice"]["MB_a"][2])
P.i_or = int(np.argmax(P.mb[:, 2] < _zor))
P.canal_path = np.concatenate([P.mb[P.i_or:], np.array(P.ext[1:])]) if len(P.ext) > 1 else P.mb[P.i_or:]
P.apical = resample(P.canal_path[::-1], 0.02)
P.s_ap = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P.apical, axis=0), axis=1))])
P.WL_PT = P.apical[np.searchsorted(P.s_ap, P.WL_SHORT)]
P.work = P.apical[P.s_ap >= P.WL_SHORT]
P.coronal_ext = P.mb[:P.i_or][::-1]
P.L_canal = P.s_ap[-1]
P.s1 = P.prepared(0.25, 0.08, upto=P.L_canal * 0.62)
P.s3 = np.minimum(P.prepared(0.20, 0.02), P.ORIG)
P.s4 = np.minimum(P.prepared(0.25, 0.06), P.ORIG)
P.chord = np.concatenate([np.linspace(P.work[0] + np.array([-0.35, 0, 0.05]), P.work[len(P.work) // 3], 40),
                          P.work[len(P.work) // 3:], P.coronal_ext[1:]])
P.s6 = np.minimum(P.prepared(0.40, 0.06, path=P.chord), P.ORIG)
print("v3 orifice z", round(float(P.mb[P.i_or][2]), 2), "canal length orifice→foramen", round(float(P.L_canal), 2),
      "WL from orifice", round(float(P.L_canal - P.WL_SHORT), 2), flush=True)
TOP = float(o[2] + st * np.nonzero(P.dentin.any((0, 1)))[0].max())
T3 = Tooth26(os.environ.get("V3_ATLAS", os.path.join(os.path.dirname(DIR), "atlas06")))
CEJ = -0.9
EXPO = float(os.environ.get("V3_EXPO", "-0.4"))


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.exposure = EXPO
    studio_world(sc, 0.6)
    return sc


def rig(sc, tgt, d=80.0):
    t = Vector(tgt)
    A.area(sc, "key", t + Vector((-0.8, -0.55, 0.35)) * d, t, d * 0.45, (1.0, 0.96, 0.9), 13000)
    A.area(sc, "fill", t + Vector((0.85, -0.45, -0.1)) * d, t, d * 0.8, (0.88, 0.94, 1.0), 3500)
    A.area(sc, "rim", t + Vector((0.3, 0.9, 0.45)) * d, t, d * 0.3, (0.9, 0.95, 1.0), 8000)


def surface_col(p):
    return T3.colour(p)


def k_file(iso, depth=0.0):
    path = P.path_from_wl(depth)
    ob, end, dirn, p, s = sweep_file(f"k{iso}", path, iso / 100.0, 0.02, mat_metal3("kS", "steel"), kind="K", shank_len=5, pitch=0.9)
    hand_handle(f"h{iso}", end, dirn, iso, mat_plastic)
    k = int(np.argmin(np.abs(p[:, 2] - P.REF[2])))
    stop_disc("stop", p[k], dirn, mat_rubber("stopM", (0.86, 0.16, 0.1, 1)))
    return path


def niti(tip, taper, depth=0.0, shank=6.0, ring=(0.8, 0.08, 0.08, 1)):
    path = P.path_from_wl(depth)
    ob, end, dirn, p, s = sweep_file("niti", path, tip, taper, mat_metal3("niS", "niti"), kind="NiTi",
                                     pitch=2.2, flutes=2, shank_len=1.0)
    ra_shank("ra", end, dirn, mat_metal3("raS", "steel"), None, rings=(ring,), mat_fn=mat_plastic)
    return path


def ghost(name, solid_prep, inner, instr, cam_tgt, ortho, w, h, extra_pts=None):
    """solid_prep: removal SDF for the tooth (None = intact); inner: list of (sdf, colour) shown inside"""
    tgt = Vector(cam_tgt)
    for part in ("t", "p", "i") if instr else ("t", "p"):
        sc = fresh(w, h)
        if part == "t":
            s = SDF if solid_prep is None else np.maximum(SDF, -solid_prep)
            me = sdf_mesh("tooth", s, o, st, surface_col)
            me.materials.append(mat_tooth3("toothS"))
            ob = bpy.data.objects.new("tooth", me)
            ob.shadow_terminator_geometry_offset = 0.6
            sc.collection.objects.link(ob)
        elif part == "i":
            instr()
        else:
            for i, (sd, col) in enumerate(inner):
                me = sdf_mesh(f"in{i}", sd, o, st)
                me.materials.append(mat_removed(f"rm{i}") if col == "removed" else mat_dyed_pulp(f"dye{i}", col))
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
# show only the canal being shaped (the MB canal below its orifice): a 1.2 mm tube around its centre line
_Z = (o[2] + st * np.arange(SDF.shape[2]))[None, None, :]
MBV = np.maximum(np.maximum(ORIG, tube_sdf(resample(P.work, 0.05), np.full(len(resample(P.work, 0.05)), 1.2), o, st, SDF.shape, band=1.6)),
                 (_Z - (P.mb[P.i_or][2] + 0.4))).astype(np.float32)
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
    tooth = T3.tooth | T3.pulp  # intact radiographic outline below the access
    acc = (P.canal & ~T3.pulp)  # the page-2 access cavity (radiolucent)
    mu = drr.mu_volume(tooth & ~acc, (T3.enamel_sdf() < 0) & T3.tooth & ~acc, T3.pulp, metal)
    Lp = drr.project(mu, st, 0.0)
    im = drr.sensor(Lp, 48, st, flip_vertical=True)  # maxillary: roots up, as mounted
    Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, "v3p3_s2.png"), dpi=(300, 300))
    # anchors in the radiograph's pixel frame (rows = z from the top, columns = x; 2.5 mm pad)
    pad = 2.5 * 48

    def px(q):
        return [float((q[0] - o[0]) / st * (48 * st) + pad), float((q[2] - o[2]) / st * (48 * st) + pad)]  # flipped: z down

    json.dump({"size": [im.shape[1], im.shape[0]], "anchors": {"WL": px(P.WL_PT), "foramen": px(P.FORAMEN), "ref": px(P.REF),
                                                                "orifice": px(P.mb[P.i_or])}},
              open(os.path.join(OUT, "v3p3_s2.json"), "w"), indent=1)


def s5_sections():
    """perpendicular cuts of the canal at 1.5, 4.5 and 7.5 mm from the WL: dentin, original canal, prepared outline"""
    from PIL import Image, ImageDraw
    from skimage.measure import find_contours

    P4 = P.s4  # final shape (25/.06) ∪ original
    work = resample(P.work, 0.02)
    sw = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(work, axis=0), axis=1))])
    px_mm, R = 120, 2.6  # 120 px/mm (≈ 3 × 300 dpi at 1:1 … printed at ~25 mm per panel)
    n = int(2 * R * px_mm)
    tiles, stats = [], []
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
        sd_o = 0.5 - sample(P.canal.astype(np.float32), o, st, flat).reshape(n, n)  # raw micro-CT canal mask (keeps the ribbon)
        sd_p = sample(P4, o, st, flat).reshape(n, n)
        img = np.zeros((n, n, 4), np.uint8)
        lab, _ = nd.label(sd_t < 0)  # keep only the root that holds this canal
        dent = lab == lab[n // 2, n // 2] if lab[n // 2, n // 2] else sd_t < 0
        lo, nlo = nd.label(sd_o < 0)
        yy, xx = np.mgrid[0:n, 0:n]
        rr = np.hypot(yy - n // 2, xx - n // 2) / px_mm
        near = [c for c in range(1, nlo + 1) if rr[lo == c].min() < 1.0]  # this canal (incl. its ribbon/isthmus parts)
        sd_o = np.where(np.isin(lo, near), sd_o, 1.0)
        lp, _ = nd.label(sd_p < 0)
        sd_p = np.where(lp == lp[n // 2 - 3:n // 2 + 4, n // 2 - 3:n // 2 + 4].max(), sd_p, 1.0)
        base = np.array([232, 190, 112])  # cut dentin (as tissue3)
        # dentin shading: lighter predentin next to the canal, slightly darker toward the root surface, fine grain
        dcan = nd.distance_transform_edt(sd_o > 0) / px_mm
        tone = 1.06 - 0.10 * np.clip(dcan / 1.6, 0, 1) - 0.06 * np.clip((sd_t + 0.5) / 0.5, 0, 1)
        grain = 1 + 0.025 * nd.gaussian_filter(np.random.default_rng(3).normal(0, 1, (n, n)), 1.2)
        img[dent, :3] = np.clip(base[None] * (tone * grain)[dent][:, None], 0, 255).astype(np.uint8)
        img[dent, 3] = 255
        rim = dent & (sd_t > -0.12)
        img[rim, :3] = [160, 118, 72]  # cementum
        can = sd_o < 0
        img[can, :3] = [168, 14, 20]
        img[can, 3] = 255
        pim = Image.fromarray(img, "RGBA")
        dr = ImageDraw.Draw(pim)
        for cont in find_contours(sd_p, 0.0):
            dr.line([(float(x), float(y)) for y, x in cont], fill=(22, 92, 220, 255), width=6)
        # canal wall left untouched by the preparation: original boundary pixels outside the prepared shape
        can_m = sd_o < 0
        edge = can_m & ~nd.binary_erosion(can_m)
        untouched = float((edge & (sd_p > 0.01)).sum()) / max(int(edge.sum()), 1)
        dims = np.argwhere(can_m) / px_mm
        ext = (np.ptp(dims[:, 0]), np.ptp(dims[:, 1])) if len(dims) else (0, 0)
        stats.append({"mm_from_WL": d, "untouched_wall": round(untouched, 2), "canal_extent_mm": [round(float(max(ext)), 2), round(float(min(ext)), 2)]})
        tiles.append((d, pim))
    out = Image.new("RGBA", (2 * n + 60, 2 * n + 60), (0, 0, 0, 0))  # 2 × 2: 7.5 | 4.5 / 1.5 | (legend)
    for k, (_, t) in enumerate(tiles):
        out.alpha_composite(t, ((k % 2) * (n + 60), (k // 2) * (n + 60)))
    out.save(os.path.join(OUT, "v3p3_s5.png"), dpi=(300, 300))
    print("sections", stats, flush=True)
    json.dump({"levels_mm_from_WL": [d for d, _ in tiles], "tile_px": n, "gap_px": 60, "px_per_mm": px_mm, "stats": stats},
              open(os.path.join(OUT, "v3p3_s5.json"), "w"))


cor = P.mb[P.i_or]
PR6 = P.prepared(0.40, 0.06, path=P.chord)  # the straightened preparation alone (blue)
mid = at(0.5)
api = at(0.18)
# dentin removed in each step (SDF > 0 in the canal space, so max(prep, SDF) = removed dentin)
G20 = P.prepared(0.20, 0.02)
G25 = P.prepared(0.25, 0.06)
R1 = np.maximum(P.s1, SDF)
R3 = np.maximum(np.maximum(G20, SDF), -P.s1)
R4 = np.maximum(np.maximum(G25, SDF), -np.minimum(P.s1, G20))
VOL = {k: round(float((v < 0).sum() * st ** 3), 2) for k, v in (("s1", R1), ("s3", R3), ("s4", R4))}
print("removed dentin mm3", VOL, flush=True)
json.dump(VOL, open(os.path.join(OUT, "v3p3_removed.json"), "w"))
jobs = {
    "v3p3_s1": lambda: ghost("v3p3_s1", np.minimum(P.s1, ORIG), [(MBV, RED), (R1, "removed")],
                             lambda: niti(0.25, 0.08, L * 0.62, ring=(0.9, 0.9, 0.9, 1)),
                             (cor[0], 0, cor[2] + 1.5), 13.0, 1000, 1300),
    "v3p3_s2": s2_radiograph,
    "v3p3_s3": lambda: ghost("v3p3_s3", np.minimum(P.s3, P.s1), [(MBV, RED), (R3, "removed")], lambda: k_file(15),
                             (api[0], 0, api[2] + 1.5), 10.0, 1000, 1300),
    "v3p3_s4": lambda: ghost("v3p3_s4", np.minimum(P.s4, P.s1), [(MBV, RED), (R4, "removed")], lambda: niti(0.25, 0.06),
                             (mid[0], 0, mid[2]), 11.0, 1000, 1300),
    "v3p3_s5": s5_sections,
    "v3p3_s6": lambda: ghost("v3p3_s6", P.s6, [(PR6, BLUE), (np.maximum(MBV, -PR6 + 0.03), RED)], None,
                             (api[0], 0, api[2] + 1.5), 10.0, 1000, 1300),
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
