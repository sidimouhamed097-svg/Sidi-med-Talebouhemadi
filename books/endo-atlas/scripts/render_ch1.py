"""ENDODONTİ KLİNİK ATLASI · Chapter 1 plates for one prepared micro-CT specimen (prep_single.py → specimen.py).
v3 look (tissue3 materials, Khronos PBR Neutral, studio world), transparent film for the dark page plates.

  <id>_bl      labio-lingual (bucco-lingual) section through the canal: enamel, DEJ, dentin, pulp, cementum
  <id>_md      mesio-distal section through the canal (the view of a periapical film)
  <id>_ghost   canal system inside the intact tooth: _t surface / _p pulp, labial and proximal (`_ghostL`, `_ghostP`)
  <id>_apex    apical 4 mm, sectioned through the canal: anatomical apex vs foramen (close-up)
  <id>_xs      cross-sections at the cervical, middle and apical thirds (slabs, from incisal)
  <id>_drr     simulated periapical radiograph (computed from the specimen)

python render_ch1.py <spec dir> <out> <id> <kind incisor|canine|premolar|molar> [--samples 96] [--scale 1] [--only a,b]
       [--maxillary] (radiograph mounted crown down) [--clean r] (open the pulp mask by r voxels)
"""
import json
import math
import os
import sys

args = sys.argv[1:]
DIR, OUT, ID, KIND = args[:4]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 96
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
ONLY = args[args.index("--only") + 1] if "--only" in args else None
MAX = "--maxillary" in args
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import atlas_scene as A  # noqa: E402
from specimen import Specimen  # noqa: E402
from tissue3 import mat_pulp3, mat_tooth3, studio_world  # noqa: E402
from voxel import sdf_mesh  # noqa: E402

CLEAN = int(args[args.index("--clean") + 1]) if "--clean" in args else 0
M = Specimen(DIR, KIND, CLEAN)
o, st = M.o, M.st
EXPO = float(os.environ.get("V3_EXPO", "-0.4"))
LEN = M.lm["length"]
ZMID = (M.top + float(M.zs[np.nonzero(M.tooth.any((0, 1)))[0].min()])) / 2
FO = np.array(M.lm["foramen"])
AP = M.anat_apex  # root tip (anatomical apex)
CL = M.CL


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
    ob.shadow_terminator_geometry_offset = 0.4
    sc.collection.objects.link(ob)
    return ob


def save(sc, cam, name, pts, extra=None):
    js = {"size": [sc.render.resolution_x, sc.render.resolution_y],
          "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}}
    js.update(extra or {})
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def canal_at(z):
    """centre of the canal at height z (from the centre line)"""
    i = int(np.argmin(np.abs(CL[:, 2] - z)))
    return CL[i]


def plane(n, p0):
    n = np.asarray(n, float); n /= np.linalg.norm(n)
    X, Y, Z = np.meshgrid(M.xs, M.ys, M.zs, indexing="ij", sparse=True)
    f = ((X - p0[0]) * n[0] + (Y - p0[1]) * n[1] + (Z - p0[2]) * n[2]).astype(np.float32)
    return f, (lambda p: (np.asarray(p) - p0) @ n)


def lights(sc, t, view, d=90.0, k=1.0):
    t = Vector(t)
    v = Vector(view).normalized()
    side = v.cross(Vector((0, 0, 1))).normalized()
    A.area(sc, "key", t + (v * 0.7 - side * 0.55 + Vector((0, 0, 0.6))) * d, t, d * 0.33, (1.0, 0.95, 0.88), 15000 * k)
    A.area(sc, "fill", t + (v * 0.8 + side * 0.6 - Vector((0, 0, 0.1))) * d, t, d * 0.9, (0.85, 0.91, 1.0), 2000 * k)
    A.area(sc, "rimL", t + (-v * 0.7 - side * 0.6 + Vector((0, 0, 0.3))) * d, t, d * 0.15, (0.85, 0.92, 1.0), 7000 * k)
    A.area(sc, "rimR", t + (-v * 0.6 + side * 0.7 + Vector((0, 0, 0.4))) * d, t, d * 0.15, (1.0, 0.94, 0.86), 5000 * k)


def fit_plane(axis, zmin=-1e9, zmax=1e9, deg=2):
    """cut surface through the canal centre line: the centre line's `axis` coordinate (0 = x for a labio-lingual
    cut, 1 = y for a mesio-distal cut) fitted as a polynomial in z (deg 2: a gently curved sheet that follows a
    curved root; above the orifice it continues straight). Returns ("sheet", axis, coeffs, z-range)"""
    c = CL[(CL[:, 2] >= zmin) & (CL[:, 2] <= zmax)]
    return ("sheet", axis, np.polyfit(c[:, 2], c[:, axis], deg), (float(c[:, 2].min()), float(c[:, 2].max())))


def sheet(spec):
    _, axis, co, (z0, z1) = spec

    def g(z):
        zc = np.clip(z, z0, z1)
        return np.polyval(co, zc) + np.polyval(np.polyder(co), zc) * (z - zc)
    X, Y, Z = np.meshgrid(M.xs, M.ys, M.zs, indexing="ij", sparse=True)
    f = ((X if axis == 0 else Y) - g(Z)).astype(np.float32)
    return f, (lambda p: np.asarray(p)[:, axis] - g(np.asarray(p)[:, 2]) if np.ndim(p) == 2
               else np.asarray(p)[axis] - g(np.asarray(p)[2]))


def section(name, normal, view, w=1100, h=1900, ortho=None, tgt=None, zlim=None, labels=True, through=None):
    """cutaway: keep the half on the +normal side; camera looks at the cut face from -normal (+ a slight turn).
    through: point the plane passes through (default: the canal at mid-length)"""
    c = canal_at(ZMID)
    if normal[0] == "sheet":
        f, dfun = sheet(normal)
        normal = (1.0, 0, 0) if normal[1] == 0 else (0, 1.0, 0)
    else:
        f, dfun = plane(normal, c if through is None else np.asarray(through, float))
    if zlim is not None:
        Z = M.zs[None, None, :].astype(np.float32)
        f = np.minimum(f, zlim - Z)  # keep only z < zlim (apical close-up)
    sc = fresh(w, h)
    me = sdf_mesh("hard", np.maximum(np.maximum(M.St, -M.Sp), -f), o, st, lambda p: M.colour(p, cut=dfun))
    link(sc, me, mat_tooth3(), "hard")
    me = sdf_mesh("pulp", np.maximum(M.Sp + 0.012, -f), o, st)
    link(sc, me, mat_pulp3(), "pulp")
    tgt = tgt if tgt is not None else (float(c[0]), float(c[1]), ZMID)
    ortho = ortho or LEN * 1.08
    cam = A.camera(sc, Vector(tgt) + Vector(view).normalized() * 200, tgt, up=(0, 0, 1), ortho=ortho)
    lights(sc, tgt, view)
    n = np.asarray(normal, float) / np.linalg.norm(normal)

    def on(q):
        q = np.asarray(q, float)
        return (q - n * dfun(q)).tolist()
    top = M.top
    cz = canal_at(0.8 * top)
    lab_side = -np.array([0, 1.0, 0]) if abs(n[0]) > 0.5 else -np.array([1.0, 0, 0])  # labial edge on a BL cut
    pts = {"enamel": on([cz[0], cz[1], top - 1.0]), "dentin": on([*(c[:2] + 0.45 * (np.array([M.xc, 0.0]) - c[:2])), 0.5 * top]),
           "horn": on(M.lm["chamber"]), "canal": on(canal_at(-0.45 * LEN)), "apex": on(AP), "foramen": on(FO),
           "cej": on([c[0] + lab_side[0] * 4, c[1] + lab_side[1] * 4, 0.0]), "cem": on(canal_at(-0.6 * LEN) + lab_side * 2)}
    zo = -0.25 * LEN if zlim is None else float(FO[2]) + 2.5  # orientation letters just outside the root
    kk = int(round((zo - o[2]) / st))
    ii, jj = np.nonzero(M.tooth[:, :, kk])
    x0, x1 = o[0] + st * ii.min() - 0.9, o[0] + st * ii.max() + 0.9
    y0, y1 = o[1] + st * jj.min() - 0.9, o[1] + st * jj.max() + 0.9
    cc = canal_at(zo)
    pts.update({"-y": on([cc[0], y0, zo]), "+y": on([cc[0], y1, zo]), "-x": on([x0, cc[1], zo]), "+x": on([x1, cc[1], zo])})
    save(sc, cam, name, pts)
    if not os.environ.get("ANCHORS_ONLY"):
        A.render(sc, os.path.join(OUT, name + ".png"))


def ghost(name, view, w=1000, h=1900, ortho=None):
    tgt = (float(M.xc), 0.0, ZMID)
    for part in ("t", "p"):
        sc = fresh(w, h)
        if part == "t":
            link(sc, sdf_mesh("tooth", M.St, o, st, lambda p: M.colour(p)), mat_tooth3(), "t")
        else:
            link(sc, sdf_mesh("pulp", M.Sp, o, st), mat_pulp3(), "p")
        cam = A.camera(sc, Vector(tgt) + Vector(view).normalized() * 200, tgt, up=(0, 0, 1), ortho=ortho or LEN * 1.08)
        lights(sc, tgt, view)
        if part == "t":
            save(sc, cam, name, {"canal_end": M.lm["apex"], "chamber": M.lm["chamber"], "orifice": M.lm["orifice"], "apex": AP.tolist(),
                                 "foramen": FO.tolist(), "mid": canal_at(-0.4 * LEN).tolist()})
        if os.environ.get("ANCHORS_ONLY"):
            break
        A.render(sc, os.path.join(OUT, f"{name}_{part}.png"))


def cross_sections(name, fracs=(0.15, 0.5, 0.85), w=900, h=900):
    """root slabs at fractions of the root length below the CEJ, seen from incisal at 30° (one image each)"""
    zap = float(M.zs[np.nonzero(M.tooth.any((0, 1)))[0].min()])
    meta = []
    for i, fr in enumerate(fracs, 1):
        zc = -fr * (0 - zap)
        Z = M.zs[None, None, :].astype(np.float32)
        slab = np.maximum(Z - zc, zc - 1.0 - Z)
        sc = fresh(w, h)
        cut = lambda p, zc=zc: p[:, 2] - zc  # noqa: E731
        link(sc, sdf_mesh("H", np.maximum(np.maximum(M.St, -M.Sp), slab), o, st, lambda p: M.colour(p, cut=cut)), mat_tooth3(), "H")
        link(sc, sdf_mesh("P", np.maximum(M.Sp + 0.01, slab), o, st), mat_pulp3(), "P")
        k = int(round((zc - o[2]) / st))
        ii, jj = np.nonzero(M.St[:, :, k] < 0)
        tgt = Vector((float(o[0] + st * (ii.min() + ii.max()) / 2), float(o[1] + st * (jj.min() + jj.max()) / 2), zc - 0.5))
        ortho = 1.25 * st * max(np.ptp(ii), np.ptp(jj)) + 1.2
        a = math.radians(30)
        cam = A.camera(sc, tgt + Vector((0, -math.sin(a), math.cos(a))) * 150, tgt, up=(0, 1, 0), ortho=ortho)
        A.area(sc, "key", tgt + Vector((-0.5, -0.45, 0.75)) * 70, tgt, 24, (1.0, 0.95, 0.88), 15000)
        A.area(sc, "fill", tgt + Vector((0.6, -0.6, 0.4)) * 70, tgt, 60, (0.9, 0.93, 1.0), 2600)
        A.area(sc, "rim", tgt + Vector((0.2, 0.9, 0.3)) * 70, tgt, 10, (0.85, 0.92, 1.0), 5000)
        # canal dimensions in this cut (from the specimen): major × minor axis
        pm = M.pulp[:, :, k]
        dims = None
        if pm.any():
            P2 = np.argwhere(pm) * st
            ww, vv = np.linalg.eigh(np.cov(P2.T)) if len(P2) > 3 else (None, np.eye(2))
            pr = P2 @ vv
            dims = [round(float(np.ptp(pr[:, 1])) + st, 2), round(float(np.ptp(pr[:, 0])) + st, 2)]
        c = canal_at(zc)
        save(sc, cam, f"{name}{i}", {"canal": [float(c[0]), float(c[1]), zc], "lingual": [float(tgt[0]), float(tgt[1]) + ortho * 0.42, zc],
                                     "mesial": [float(tgt[0]) + ortho * 0.42, float(tgt[1]), zc]},
             {"z": zc, "frac": fr, "canal_mm": dims})
        meta.append(dims)
        A.render(sc, os.path.join(OUT, f"{name}{i}.png"))


def radiograph(name):
    import drr
    from PIL import Image
    en = (M.enamel_sdf() < 0) & M.tooth
    mu = drr.mu_volume(M.tooth | M.pulp, en, M.pulp)
    L = drr.project(mu, st, 0.0)
    im = drr.sensor(L, 48, st, flip_vertical=MAX)
    Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, name + ".png"), dpi=(300, 300))


cz = canal_at(ZMID)
jobs = {
    f"{ID}_bl": lambda: section(f"{ID}_bl", fit_plane(0), (-1.0, -0.35, 0.12)),   # keep distal half, view from mesial
    f"{ID}_md": lambda: section(f"{ID}_md", fit_plane(1), (0.35, -1.0, 0.12)),    # keep lingual half, view from labial
    f"{ID}_ghostL": lambda: ghost(f"{ID}_ghostL", (0.0, -1.0, 0.05)),
    f"{ID}_ghostP": lambda: ghost(f"{ID}_ghostP", (1.0, 0.0, 0.05)),
    f"{ID}_apex": lambda: section(f"{ID}_apex", fit_plane(1, zmax=float(FO[2]) + 4.0), (0.25, -1.0, 0.1), w=1100,
                                  h=1100, ortho=4.6, tgt=(float(FO[0]), float(FO[1]), float(FO[2]) + 1.6),
                                  zlim=float(FO[2]) + 4.0),
    f"{ID}_xs": lambda: cross_sections(f"{ID}_xs"),
    f"{ID}_drr": lambda: radiograph(f"{ID}_drr"),
}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
