"""ENDODONTİ KLİNİK ATLASI · v2 · page 1 plates (maxillary first molar, Dundee "Maxillary First Molar with
Two Root Canals", CC BY 4.0). Rendered for 300 dpi at their printed size, on transparent film (the page puts
them on the dark plate background).

  v2p1_hero     cleared specimen, mesiobuccal 3/4 view, dyed pulp space (roots up)
  v2p1_mesial   cleared specimen, mesial view: MB1 and MB2 side by side
  v2p1_sec1..3  root sections (coronal / middle / apical third), 1.5 mm slabs seen at 25°
  v2p1_drr0/20  simulated periapical radiographs (orthoradial and 20° mesial shift), computed from the model

python render2_p1.py <atlasDir> <outDir> [--samples 128] [--scale 1] [--only a,b]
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
# reuse the page-1 landmarks (orifices, canal mid-points, horns, apices) without running its jobs
sys.argv = [sys.argv[0], DIR, os.path.join(OUT, "_v1"), "--only", "none"]
import render_p1 as P  # noqa: E402

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

import atlas_scene as A  # noqa: E402
from materials_clinical import mat_cleared, mat_cleared_im, mat_dyed_pulp, mat_surface  # noqa: E402
from voxel import sample, sdf_mesh  # noqa: E402

SD, o, st, MS = P.SD, P.origin, P.step, P.MS


def fresh(w, h, lightbox=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.exposure = 0.45
    if lightbox:  # the cleared specimen refracts the dark plate behind it instead of turning milky
        sc.cycles.film_transparent_glass = False
        sc.cycles.caustics_refractive = False  # no focused light blobs inside the roots
        sc.cycles.caustics_reflective = False
        bg = sc.world.node_tree.nodes["Background"]
        bg.inputs[0].default_value = (0.80, 0.82, 0.85, 1)  # light-box: the specimen is backlit, as photographed
        bg.inputs[1].default_value = 0.9
    return sc


def dark_rig(sc, tgt, d=90.0):
    """plate light for the dark page: big soft key, low fill, two rims that draw the specimen's edges"""
    t = Vector(tgt)
    A.area(sc, "key", t + Vector((-0.85, -0.5, 0.35)) * d, t, d * 0.45, (1.0, 0.96, 0.9), 14000)
    A.area(sc, "fill", t + Vector((0.9, -0.3, -0.2)) * d, t, d * 0.9, (0.85, 0.92, 1.0), 2500)
    A.area(sc, "rimL", t + Vector((-0.8, 0.6, -0.1)) * d, t, d * 0.25, (0.85, 0.93, 1.0), 9000)
    A.area(sc, "rimR", t + Vector((0.75, 0.65, 0.3)) * d, t, d * 0.25, (1.0, 0.95, 0.88), 7000)


def save(sc, cam, name, groups):
    out = {}
    for g, pts in groups.items():
        out[g] = ({k: A.project(sc, cam, [v])[0] for k, v in pts.items()} if isinstance(pts, dict)
                  else A.project(sc, cam, [pts])[0])
    json.dump({"size": [sc.render.resolution_x, sc.render.resolution_y], "anchors": out},
              open(os.path.join(OUT, name + ".json"), "w"), indent=1)


_D = np.load(os.path.join(DIR, "u26.npz"))
from scipy.spatial import cKDTree  # noqa: E402

_KC, _KT = cKDTree(_D["crown_pts"]), cKDTree(P.T)
C_ENAMEL, C_ROOT = np.array([0.96, 0.91, 0.80]), np.array([0.84, 0.72, 0.52])


def surface_col(p):
    """enamel (glossy ivory) on the crown, cementum (matte, warmer) on the root, blended over 0.4 mm at the CEJ"""
    dc, dt = _KC.query(p)[0], _KT.query(p)[0]
    w = np.clip((dt + 0.25 - dc) / 0.9 + 0.5, 0, 1)[:, None]
    c = C_ROOT * (1 - w) + C_ENAMEL * w
    c = c * (1 + np.random.default_rng(5).normal(0, 0.006, (len(p), 1)))
    return np.concatenate([c, 0.15 + 0.85 * w], 1)


def cleared(name, view, w, h, ortho, tgt=(0, 0, -2.3)):
    """ghost view in two passes with one camera: <name>_t (tooth surface) and <name>_p (dyed pulp space);
    build_pages blends them (the tooth at reduced opacity over the pulp), the standard way anatomical
    atlases show the canal system inside an intact tooth"""
    for part in ("t", "p"):
        sc = fresh(w, h)
        if part == "t":
            me = sdf_mesh("tooth", SD["tooth"], o, st, surface_col)
            me.materials.append(mat_surface("toothS", 0.12))
        else:
            me = sdf_mesh("pulp", nd.gaussian_filter(SD["pulp"], 0.7), o, st)
            me.materials.append(mat_dyed_pulp("pulpDye", (0.58, 0.03, 0.05, 1)))
        ob = bpy.data.objects.new(part, me)
        ob.shadow_terminator_geometry_offset = 0.6
        sc.collection.objects.link(ob)
        cam = A.camera(sc, Vector(tgt) + Vector(view).normalized() * 200, tgt, up=(0, 0, -1), ortho=ortho)
        dark_rig(sc, tgt)
        if part == "t":
            save(sc, cam, name, P.anchors)
        A.render(sc, os.path.join(OUT, f"{name}_{part}.png"))


def section(name, zc, w=900, h=900, thick=1.5, tilt=38.0):
    """a 1.5 mm root slab cut at zc (top face) seen from occlusal at `tilt`: dentin, cementum ring, dyed canals"""
    sc = fresh(w, h)
    Z = o[2] + st * np.arange(SD["tooth"].shape[2])
    slab = np.maximum(Z - zc, zc - thick - Z)[None, None, :].astype(np.float32)
    St, Sp = SD["tooth"], nd.gaussian_filter(SD["pulp"], 0.6)

    def col(p):
        depth = -sample(St, o, st, p)
        top = np.abs(p[:, 2] - zc) < 0.04
        dentin = np.array([0.86, 0.75, 0.56])
        cem = np.array([0.70, 0.56, 0.36])
        side = np.array([0.80, 0.68, 0.48])
        c = np.where((depth < 0.14)[:, None], cem, np.where(top[:, None], dentin, side))
        n = 1 + np.random.default_rng(2).normal(0, 0.008, (len(p), 1))
        gloss = np.where(top, 0.55, 0.15)[:, None]  # the cut face is moist and slightly glossy
        return np.concatenate([c * n, gloss], 1)

    me = sdf_mesh(name + "D", np.maximum(np.maximum(St, -Sp), slab), o, st, col)
    me.materials.append(mat_surface("dentinCut", 0.15))
    sc.collection.objects.link(bpy.data.objects.new(name + "D", me))
    me = sdf_mesh(name + "P", np.maximum(Sp + 0.01, slab), o, st)
    me.materials.append(mat_dyed_pulp("pulpDye", (0.80, 0.05, 0.07, 1)))
    sc.collection.objects.link(bpy.data.objects.new(name + "P", me))
    k = int(round((zc - o[2]) / st))
    ii, jj = np.nonzero(St[:, :, k] < 0)
    tgt = Vector((float(o[0] + st * ii.mean()), float(o[1] + st * jj.mean()), zc - thick / 2))
    a = math.radians(tilt)
    cam = A.camera(sc, tgt + Vector((0, -math.sin(a), math.cos(a))) * 150, tgt, up=(0, 1, 0), ortho=13.0)
    dark_rig(sc, tgt, 70)
    # canal labels from the pulp components in the cut (same rule as v1 page)
    lab, n = nd.label(SD["pulp"][:, :, k] < 0)
    can, mbs = {}, []
    for c in range(1, n + 1):
        ci, cj = np.nonzero(lab == c)
        if len(ci) < 4:
            continue
        q = np.array([o[0] + st * ci.mean(), o[1] + st * cj.mean(), zc])
        best = min(P.AP.items(), key=lambda kv: np.linalg.norm(
            (P.ORI[kv[0]] + (kv[1] - P.ORI[kv[0]]) * np.clip((zc - P.ORI[kv[0]][2]) / (kv[1][2] - P.ORI[kv[0]][2]), 0, 1))[:2] - q[:2]))[0]
        if best.startswith("MB"):
            mbs.append(q.tolist())
        else:
            can[best] = q.tolist()
    mbs.sort(key=lambda q: q[1])
    if len(mbs) >= 2:
        can["MB_a"], can["MB_b"] = mbs[0], mbs[-1]
    elif mbs:
        can["MB"] = mbs[0]
    save(sc, cam, name, {"canals": can, "mesial": [tgt[0] + MS * 5.8, tgt[1], zc], "buccal": [tgt[0], tgt[1] - 5.4, zc]})
    A.render(sc, os.path.join(OUT, name + ".png"))


def radiographs():
    import drr
    from PIL import Image

    tooth, pulp = P.tooth, P.pulp
    kc = int(round((0 - o[2]) / st))
    kt = int(round((float(P.T[:, 2].max()) - o[2]) / st))
    mu = drr.mu_volume(tooth, drr.enamel_shell(tooth, st, kc, kt), pulp)
    for deg in (0, 20):
        L = drr.project(mu, st, MS * deg)
        im = drr.sensor(L, 48, st, flip_vertical=True)  # maxillary: roots up, as mounted
        Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, f"v2p1_drr{deg}.png"), dpi=(300, 300))


sv = Vector((math.sin(math.radians(35)) * MS, -math.cos(math.radians(35)), 0.0))  # mesiobuccal 3/4
jobs = {
    "v2p1_hero": lambda: cleared("v2p1_hero", sv, 1500, 1750, 23.0),
    "v2p1_mesial": lambda: cleared("v2p1_mesial", (MS, 0, 0), 1200, 1750, 23.0),
    "v2p1_sec1": lambda: section("v2p1_sec1", -3.5),
    "v2p1_sec2": lambda: section("v2p1_sec2", -7.0),
    "v2p1_sec3": lambda: section("v2p1_sec3", -10.0),
    "v2p1_drr": radiographs,
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
