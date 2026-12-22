"""ENDODONTİ KLİNİK ATLASI · v3 · page 1 plates from the micro-CT maxillary first molar (Melbourne Dental School,
CC BY 4.0; prep_mel26.py). Rendered for ≥300 dpi at the printed size, transparent film on the dark plate.

  v3p1_hero    buccolingual cutaway through the MB and palatal canals, 3/4 view: enamel, DEJ, dentin, cementum,
               pulp (vital tissue) — the four tissues in true colour
  v3p1_canals  the real canal system (micro-CT pulp space) inside the intact tooth, mesial view (ghost, 2 passes)
  v3p1_secN    root cross-sections cut from the micro-CT volume (coronal / middle / apical third)
  v3p1_drr     simulated periapical radiographs (0° / 20° mesial shift) computed from the micro-CT volume

python render3_p1.py <atlas06> <outDir> [--samples 160] [--scale 1] [--only a,b]
"""
import json
import math
import os
import sys

args = sys.argv[1:]
DIR, OUT = args[0], args[1]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 160
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from scipy import ndimage as nd  # noqa: E402

import atlas_scene as A  # noqa: E402
from tissue3 import Tooth26, mat_metal3, mat_pulp3, mat_tooth3, studio_world  # noqa: E402,F401
from voxel import sample, sdf_mesh  # noqa: E402

M = Tooth26(DIR)
o, st, MS = M.o, M.st, M.MS


EXPO = float(os.environ.get("V3_EXPO", "-0.4"))
LOOK = os.environ.get("V3_LOOK", "AgX - Punchy")


def fresh(w, h, look=None):
    look = look or LOOK
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    VT = os.environ.get("V3_VT", "Khronos PBR Neutral")
    sc.view_settings.view_transform = VT
    if VT == "AgX":
        sc.view_settings.look = look
    sc.view_settings.exposure = EXPO
    studio_world(sc, 0.5)
    return sc


def rig(sc, tgt, d=90.0, k=1.0):
    """plate light: one large warm key (upper left front), a weak cool fill, two hard-ish rims for the edges"""
    t = Vector(tgt)
    A.area(sc, "key", t + Vector((-0.8, -0.55, 0.55)) * d, t, d * 0.35, (1.0, 0.95, 0.88), 16000 * k)
    A.area(sc, "fill", t + Vector((0.9, -0.35, -0.15)) * d, t, d * 0.9, (0.82, 0.9, 1.0), 1500 * k)
    A.area(sc, "rimL", t + Vector((-0.7, 0.7, 0.1)) * d, t, d * 0.15, (0.8, 0.9, 1.0), 7000 * k)
    A.area(sc, "rimR", t + Vector((0.7, 0.7, 0.35)) * d, t, d * 0.15, (1.0, 0.94, 0.86), 6000 * k)


def save(sc, cam, name, groups, extra=None):
    out = {}
    for g, pts in groups.items():
        out[g] = ({k: A.project(sc, cam, [v])[0] for k, v in pts.items()} if isinstance(pts, dict)
                  else A.project(sc, cam, [pts])[0])
    js = {"size": [sc.render.resolution_x, sc.render.resolution_y], "anchors": out}
    js.update(extra or {})
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def link(sc, me, mat, name):
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.shadow_terminator_geometry_offset = 0.4
    sc.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- the cut plane through the MB and P canals
mb, pc = M.MID["MB_a"], M.MID["P"]


def best_plane():
    """vertical plane that cuts the longest run of the MB and palatal canals (search angle and offset around the
    line joining their mid-root points); scored by pulp-space voxels within 0.06 mm of the plane, root part only"""
    idx = np.argwhere(M.pulp)
    pts = o + idx * st
    pts = pts[pts[:, 2] < -2.5]
    c = (mb + pc) / 2
    base = math.atan2(pc[1] - mb[1], pc[0] - mb[0])
    best = None
    for da in np.radians(np.arange(-30, 31, 2.0)):
        a = base + da
        uu = np.array([math.cos(a), math.sin(a), 0.0])
        nn = np.array([uu[1], -uu[0], 0.0])
        for off in np.arange(-1.2, 1.21, 0.1):
            d = (pts - c) @ nn - off
            near = np.abs(d) < 0.06
            # both canals must be cut: count MB-side and P-side separately, take the smaller
            side = (pts - c) @ uu
            sc_ = min(int((near & (side < 0)).sum()), int((near & (side > 0)).sum()))
            if best is None or sc_ > best[0]:
                best = (sc_, uu, nn, c + nn * off)
    print("cut plane: score", best[0], "u", best[1].round(3), "P0", best[3].round(2), flush=True)
    return best[1], best[2], best[3]


u, nrm, P0 = best_plane()
P0 = P0.copy()
if nrm @ np.array([-MS, 0, 0]) < 0:  # keep the distal part
    nrm = -nrm
P0[2] = 0
M.cut_u = u[:2]


def plane_d(p):
    return (np.asarray(p) - P0) @ nrm


def plane_field():
    X, Y, Z = np.meshgrid(M.xs, M.ys, M.zs, indexing="ij", sparse=True)
    return ((X - P0[0]) * nrm[0] + (Y - P0[1]) * nrm[1]).astype(np.float32)


def hero(name="v3p1_hero", w=1500, h=1750, ortho=24.0, az=50.0, el=16.0):
    sc = fresh(w, h)
    D = plane_field()
    Sh = np.maximum(np.maximum(M.St, -M.Sp), -D)  # hard tissue, distal half, pulp space hollow
    me = sdf_mesh("hard", Sh, o, st, lambda p: M.colour(p, cut=plane_d))
    link(sc, me, mat_tooth3(), "hard")
    me = sdf_mesh("pulp", np.maximum(M.Sp + 0.012, -D), o, st)
    link(sc, me, mat_pulp3(), "pulp")
    # view: from the cut side (−nrm), rotated toward buccal, slightly from occlusal; crown up
    a = math.radians(az)
    bu = np.array([0, -1.0, 0])
    side = -nrm * math.cos(a) + bu * math.sin(a)
    side = side / np.linalg.norm(side)
    v = Vector((side[0] * math.cos(math.radians(el)), side[1] * math.cos(math.radians(el)), math.sin(math.radians(el))))
    tgt = Vector((float(P0[0]), float(P0[1]), -2.6))
    cam = A.camera(sc, tgt + v * 200, tgt, up=(0, 0, 1), ortho=ortho)
    # key grazes the cut face from the upper side opposite the buccal surface: relief + tissue edges read
    t = tgt
    kd = -nrm * 0.7 - np.array([0, -1.0, 0]) * 0.25
    A.area(sc, "key", t + Vector((*kd[:2], 0.75)) * 90, t, 30, (1.0, 0.96, 0.9), 15000)
    A.area(sc, "fill", t + Vector((*(-nrm * 0.6 + np.array([0, -1.0, 0]) * 0.6)[:2], -0.1)) * 90, t, 80, (0.82, 0.9, 1.0), 1800)
    A.area(sc, "rim", t + Vector((*(nrm * 0.6 - u * 0.5)[:2], 0.4)) * 90, t, 12, (0.85, 0.92, 1.0), 9000)
    A.area(sc, "rim2", t + Vector((*(nrm * 0.5 + np.array([0, -1.0, 0]) * 0.7)[:2], 0.2)) * 90, t, 12, (1.0, 0.93, 0.85), 6000)
    # label anchors on the cut face
    def on_cut(q):
        q = np.asarray(q, float)
        return (q - nrm * plane_d(q)).tolist()
    top = M.top
    cusp = on_cut([P0[0] - u[0] * 3.2, P0[1] - u[1] * 3.2, top - 1.2])
    anchors = {
        "enamel": on_cut(np.array([mb[0], mb[1], 0]) + np.array([0, 0, 0]) + np.array([0, 0, top - 1.3]) - np.array([0, 0, 0])),
        "dentin": on_cut([P0[0] - u[0] * 2.5, P0[1] - u[1] * 2.5, 2.0]),
        "pulp": on_cut([P0[0], P0[1], 1.8]),
        "mb": on_cut([mb[0], mb[1], -6.0]),
        "p": on_cut([pc[0], pc[1], -6.0]),
        "cej": on_cut([P0[0] - u[0] * 5.7, P0[1] - u[1] * 5.7, M.cej(P0[0] - u[0] * 5.7)]),
        "cem": on_cut([mb[0] - u[0] * 1.6, mb[1] - u[1] * 1.6, -8.0]),
        "cusp": cusp,
    }
    save(sc, cam, name, {"a": anchors}, {"plane": {"P0": P0.tolist(), "n": nrm.tolist(), "u": u.tolist()}})
    A.render(sc, os.path.join(OUT, name + ".png"))


def canals3d(name="v3p1_canals", view=None, w=1200, h=1750, ortho=23.0, tgt=(0, 0, -2.6)):
    """micro-CT 3D reconstruction: the real pulp space (vital tissue colours) inside the tooth. Two passes from one
    camera: <name>_t (surface) and <name>_p (pulp); the page lays the surface at reduced opacity over the pulp"""
    view = view or (MS, 0, 0)
    for part in ("t", "p"):
        sc = fresh(w, h)
        if part == "t":
            me = sdf_mesh("tooth", M.St, o, st, lambda p: M.colour(p))
            link(sc, me, mat_tooth3(), "t")
        else:
            me = sdf_mesh("pulp", M.Sp, o, st)
            link(sc, me, mat_pulp3(), "p")
        cam = A.camera(sc, Vector(tgt) + Vector(view).normalized() * 200, tgt, up=(0, 0, 1), ortho=ortho)
        rig(sc, tgt)
        if part == "t":
            save(sc, cam, name, {"ori": {k: v.tolist() for k, v in M.ORI.items()},
                                 "apex": {k: v.tolist() for k, v in M.AP.items()},
                                 "mid": {k: v.tolist() for k, v in M.MID.items()},
                                 "chamber": [float(M.chamber_c[0]), float(M.chamber_c[1]), 1.2]})
        A.render(sc, os.path.join(OUT, f"{name}_{part}.png"))


def section(name, zc, w=900, h=900, thick=1.2, tilt=35.0, ortho=12.5):
    """a slab of the micro-CT root complex cut at zc (top face), seen from occlusal-buccal at `tilt`"""
    sc = fresh(w, h)
    Z = M.zs[None, None, :].astype(np.float32)
    slab = np.maximum(Z - zc, zc - thick - Z)
    cut = lambda p: p[:, 2] - zc  # noqa: E731
    me = sdf_mesh(name + "H", np.maximum(np.maximum(M.St, -M.Sp), slab), o, st, lambda p: M.colour(p, cut=cut))
    link(sc, me, mat_tooth3(), name + "H")
    me = sdf_mesh(name + "P", np.maximum(M.Sp + 0.01, slab), o, st)
    link(sc, me, mat_pulp3(), name + "P")
    k = int(round((zc - o[2]) / st))
    ii, jj = np.nonzero(M.St[:, :, k] < 0)
    tgt = Vector((float(o[0] + st * (ii.min() + ii.max()) / 2), float(o[1] + st * (jj.min() + jj.max()) / 2), zc - thick / 2))
    ortho = max(ortho, 1.18 * st * max(np.ptp(ii), np.ptp(jj)) + 1.5)
    a = math.radians(tilt)
    cam = A.camera(sc, tgt + Vector((0, -math.sin(a), math.cos(a))) * 150, tgt, up=(0, 1, 0), ortho=ortho)
    t = tgt
    A.area(sc, "key", t + Vector((-0.5, -0.45, 0.75)) * 70, t, 24, (1.0, 0.95, 0.88), 15000)
    A.area(sc, "fill", t + Vector((0.6, -0.6, 0.4)) * 70, t, 60, (0.9, 0.93, 1.0), 2600)
    A.area(sc, "rim", t + Vector((0.2, 0.9, 0.3)) * 70, t, 10, (0.85, 0.92, 1.0), 5000)
    # canal labels: pulp components in the cut, named by the nearest root (roots named in relabel_mel26)
    lab, n = nd.label(M.Sp[:, :, k] < 0)
    can = {}
    for c in range(1, n + 1):
        ci, cj = np.nonzero(lab == c)
        if len(ci) < 4:
            continue
        q = np.array([o[0] + st * ci.mean(), o[1] + st * cj.mean(), zc])
        nm = min(("MB_a", "DB", "P"), key=lambda kk: np.linalg.norm(
            (M.ORI[kk] + (M.AP[kk] - M.ORI[kk]) * np.clip((zc - M.ORI[kk][2]) / (M.AP[kk][2] - M.ORI[kk][2]), 0, 1))[:2] - q[:2]))
        if nm not in can or len(ci) > can[nm][1]:
            can[nm] = (q.tolist(), len(ci))
    # ribbon: buccolingual extent / width of the MB canal in this cut (from the micro-CT)
    extra = {}
    if "MB_a" in can:
        qq = np.array(can["MB_a"][0])
        ci, cj = np.nonzero(lab == lab[int(round((qq[0] - o[0]) / st)), int(round((qq[1] - o[1]) / st))])
        if len(ci):
            P2 = np.stack([ci, cj], 1) * st
            w_, v_ = np.linalg.eigh(np.cov(P2.T)) if len(ci) > 3 else (np.zeros(2), np.eye(2))
            pr = P2 @ v_
            extra["mb_dims_mm"] = [round(float(np.ptp(pr[:, 1])) + st, 2), round(float(np.ptp(pr[:, 0])) + st, 2)]
    save(sc, cam, name, {"canals": {k: v[0] for k, v in can.items()}, "buccal": [tgt[0], tgt[1] - 5.6, zc],
                         "mesial": [tgt[0] + MS * 5.6, tgt[1], zc]}, dict(extra, z=zc))
    A.render(sc, os.path.join(OUT, name + ".png"))


def radiographs():
    import drr
    from PIL import Image

    en = (M.enamel_sdf() < 0) & M.tooth
    mu = drr.mu_volume(M.tooth | M.pulp, en, M.pulp)
    for deg in (0, 20):
        L = drr.project(mu, st, MS * deg)
        im = drr.sensor(L, 48, st, flip_vertical=True)  # maxillary: roots up, as mounted
        Image.fromarray(drr.frame(im, 46)).save(os.path.join(OUT, f"v3p1_drr{deg}.png"), dpi=(300, 300))


jobs = {"v3p1_hero": hero,
        "v3p1_canals": canals3d,
        "v3p1_sec1": lambda: section("v3p1_sec1", -7.0),
        "v3p1_sec2": lambda: section("v3p1_sec2", -9.0),
        "v3p1_sec3": lambda: section("v3p1_sec3", -11.0),
        "v3p1_drr": radiographs}
for nm, fn in jobs.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
