"""ENDODONTİ KLİNİK ATLASI · book · Chapter 2 plates (clinical examination and pulp testing): original 3D scenes on
the micro-CT teeth (Melbourne Dental School, CC BY 4.0) with instruments modelled to typical sizes.

  c2_cold_ok    cold test: refrigerant-soaked cotton pellet in cotton pliers on the middle third of the labial
                enamel of tooth 11 (correct site)
  c2_cold_bad   wrong: pellet on the cervical third touching the gingival margin (gingiva modelled as a collar
                at the CEJ) → response from soft tissue / root surface, not from the pulp
  c2_ept        electric pulp test: probe tip with conductor medium on the incisal third/edge of 11 (Bender 1989)
  c2_bite       bite test: Tooth Slooth–type cup on a single cusp of the maxillary first molar (26)

python render_ch2.py <sp_11 dir> <atlas06 dir> <outDir> [--samples 128] [--scale 1] [--only a,b]
"""
import json
import math
import os
import sys

args = sys.argv[1:]
D11, D26, OUT = args[0], args[1], args[2]
SAMPLES = int(args[args.index("--samples") + 1]) if "--samples" in args else 128
SCALE = float(args[args.index("--scale") + 1]) if "--scale" in args else 1.0
ONLY = args[args.index("--only") + 1] if "--only" in args else None
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

import atlas_scene as A  # noqa: E402
from instruments import _frames, lathe, resample  # noqa: E402
from materials_clinical import mat_plastic, mat_rubber  # noqa: E402,F401
from tissue3 import _mat, mat_metal3, mat_tooth3, studio_world  # noqa: E402
from voxel import sdf_mesh  # noqa: E402


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.exposure = -0.4
    studio_world(sc, 0.5)
    return sc


def rig(sc, t, d=60.0, k=1.0):
    t = Vector(t)
    A.area(sc, "key", t + Vector((-0.6, -0.75, 0.55)) * d, t, d * 0.35, (1.0, 0.95, 0.88), 14000 * k * (d / 60) ** 2)
    A.area(sc, "fill", t + Vector((0.85, -0.45, -0.1)) * d, t, d * 0.9, (0.82, 0.9, 1.0), 1600 * k * (d / 60) ** 2)
    A.area(sc, "rim", t + Vector((0.3, 0.9, 0.4)) * d, t, d * 0.15, (0.85, 0.92, 1.0), 6000 * k * (d / 60) ** 2)


def link(sc, me, mat, name):
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.shadow_terminator_geometry_offset = 0.4
    sc.collection.objects.link(ob)
    return ob


def mesh(name, P, F, mat, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.asarray(P).tolist(), [], F)
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(name, path, rfun, mat, m=24, flat=1.0):
    """tube along path, radius rfun(t∈[0,1]); flat < 1 squashes the section along the binormal (pliers beaks)"""
    p = resample(np.asarray(path, float), 0.05)
    t, N, B = _frames(p)
    L = len(p)
    V, F = [], []
    for i in range(L):
        r = rfun(i / (L - 1))
        for k in range(m):
            a = 2 * math.pi * k / m
            V.append(p[i] + r * (math.cos(a) * N[i] + flat * math.sin(a) * B[i]))
    for i in range(L - 1):
        for k in range(m):
            F.append((i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k))
    V += [p[0], p[-1]]
    c0, c1 = len(V) - 2, len(V) - 1
    for k in range(m):
        F.append((c0, (k + 1) % m, k))
        F.append((c1, (L - 1) * m + k, (L - 1) * m + (k + 1) % m))
    return mesh(name, V, F, mat)


def mat_cotton():
    m, nt, b = _mat("cotton")
    b.inputs["Base Color"].default_value = (0.93, 0.95, 0.97, 1)
    b.inputs["Roughness"].default_value = 0.95
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.6, 0.6)
    return m


def mat_frost():
    """refrigerant frost on the pellet: pale blue sheen"""
    m, nt, b = _mat("frost")
    b.inputs["Base Color"].default_value = (0.82, 0.92, 1.0, 1)
    b.inputs["Roughness"].default_value = 0.6
    b.inputs["Subsurface Weight"].default_value = 0.4
    return m


def mat_gum():
    m, nt, b = _mat("gum")
    b.inputs["Base Color"].default_value = (0.78, 0.42, 0.42, 1)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.5
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.3)
    return m


def mat_comp():
    m, nt, b = _mat("composite")
    b.inputs["Base Color"].default_value = (0.92, 0.88, 0.78, 1)
    b.inputs["Roughness"].default_value = 0.25
    return m


def mat_paste():
    m, nt, b = _mat("paste")
    b.inputs["Base Color"].default_value = (0.35, 0.7, 0.9, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Subsurface Weight"].default_value = 0.3
    return m


def pellet(name, c, r, mat, seed=1):
    """fluffy cotton pellet: displaced icosphere"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=r, location=c)
    o = bpy.context.active_object
    o.name = name
    rng = np.random.default_rng(seed)
    ph = rng.normal(size=(6, 3))
    for v in o.data.vertices:
        q = np.array(v.co) / r
        d = 0.07 * sum(math.sin(7 * (q @ ph[i]) + i) for i in range(6)) / 6 + 0.012 * rng.normal()
        v.co = Vector(np.array(v.co) * (1 + d))
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(mat)
    return o


def pliers(tipA, tipB, direction, mat, length=60.0):
    """college (cotton) pliers: two beaks from a common hinge, bent tips; tipA/tipB hold the pellet"""
    d = np.asarray(direction, float) / np.linalg.norm(direction)
    for nm, tp, sgn in (("beakA", tipA, 1), ("beakB", tipB, -1)):
        tp = np.asarray(tp, float)
        mid = (np.asarray(tipA) + np.asarray(tipB)) / 2
        side = tp - mid
        bend = tp + d * 3.0 + np.array([0, 0, 2.5])
        path = [tp, tp + d * 1.2 + np.array([0, 0, 0.8]), bend, bend + d * 10 + side * 0.6, mid + d * length + side * 2.2]
        P = [np.asarray(x) for x in path]
        tube(nm, P, lambda t: 0.35 + 0.9 * t, mat, m=20, flat=0.45)


# ---------------------------------------------------------------- tooth 11 (specimen)
def tooth11(sc):
    from specimen import Specimen
    M = Specimen(D11, "incisor", 0)
    me = sdf_mesh("tooth", M.St, M.o, M.st, lambda p: M.colour(p))
    link(sc, me, mat_tooth3(), "tooth")
    return M


def labial_point(M, frac):
    """point on the labial (−y) surface at height frac of the crown (0 = CEJ, 1 = incisal edge), mid-mesiodistal"""
    z = frac * M.top
    k = int(round((z - M.o[2]) / M.st))
    i = int(round((M.xc - M.o[0]) / M.st))
    col = np.nonzero(M.tooth[i, :, k])[0]
    return np.array([M.xc, M.o[1] + M.st * col.min(), z])


def gum_collar(M, sc, h=1.6):
    """a thin band of gingiva at the labial CEJ (context only)"""
    zs = np.linspace(-h, 0.8, 8)
    P, F = [], []
    xs = np.linspace(M.xc - 4.4, M.xc + 4.4, 40)
    for z in zs:
        k = int(round((z - M.o[2]) / M.st))
        for x in xs:
            i = int(round((x - M.o[0]) / M.st))
            col = np.nonzero(M.tooth[i, :, k])[0] if 0 <= i < M.tooth.shape[0] else []
            y = (M.o[1] + M.st * col.min() - 0.5) if len(col) else None
            P.append([x, y if y is not None else 0, z])
    P = np.array(P, float)
    ok = P[:, 1] != 0
    P[~ok, 1] = np.median(P[ok, 1])
    n = len(xs)
    for a in range(len(zs) - 1):
        for b in range(n - 1):
            F.append((a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b))
    return P, F


def cam11(sc, tgt, view=(0.25, -1.0, 0.25), ortho=16.0):
    return A.camera(sc, Vector(tgt) + Vector(view).normalized() * 200, Vector(tgt), up=(0, 0, 1), ortho=ortho)


def save(sc, cam, name, pts, extra=None):
    js = {"size": [sc.render.resolution_x, sc.render.resolution_y],
          "anchors": {k: A.project(sc, cam, [list(map(float, v))])[0] for k, v in pts.items()}}
    js.update(extra or {})
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def cold(name, frac, bad=False):
    sc = fresh(1300, 1500)
    M = tooth11(sc)
    p = labial_point(M, frac)
    r = 1.8
    c = p + np.array([0, -r * 0.82, 0])
    pellet("pellet", c, r, mat_frost() if not bad else mat_frost(), seed=3)
    steel = mat_metal3("pl", "steel")
    pliers(c + np.array([-0.9, -0.6, 0.6]), c + np.array([0.9, -0.6, 0.6]), (0.15, -0.55, 0.6), steel)
    pts = {"pellet": c.tolist(), "site": p.tolist(), "edge": [M.xc, labial_point(M, 0.95)[1], 0.95 * M.top], "cej": labial_point(M, 0.02).tolist()}
    if bad:
        Z = M.zs[None, None, :].astype(np.float32)
        from scipy import ndimage as nd
        G = np.maximum(np.maximum(M.St - 0.75, -M.St + 0.02), np.maximum(Z - 0.5, -3.0 - Z))  # gingival collar at the CEJ
        G = nd.gaussian_filter(G, 2.0)
        link(sc, sdf_mesh("gum", G.astype(np.float32), M.o, M.st), mat_gum(), "gum")
        pts["gum"] = (labial_point(M, 0.0) + np.array([1.6, -0.8, -0.6])).tolist()
    tgt = (M.xc, p[1], M.top * 0.45)
    cam = cam11(sc, tgt, ortho=17.0)
    rig(sc, tgt, 60)
    save(sc, cam, name, pts)
    A.render(sc, os.path.join(OUT, name + ".png"))


def ept(name="c2_ept"):
    sc = fresh(1300, 1500)
    M = tooth11(sc)
    p = labial_point(M, 0.82)
    blob = p + np.array([0, -0.25, 0])
    pellet("paste", blob, 0.55, mat_paste(), seed=5)
    steel = mat_metal3("pr", "steel")
    d = np.array([0.5, -0.55, 0.65]); d /= np.linalg.norm(d)
    tip = blob + np.array([0, -0.35, 0])
    path = [tip, tip + np.array([0, -1.4, 0.3]), tip + np.array([0.6, -2.4, 1.6]), tip + d * 12 + np.array([0.6, -2.4, 1.6])]
    tube("probe", path, lambda t: 0.45 + 0.25 * t, steel, m=20)
    lathe("handle", (tip + d * 12 + np.array([0.6, -2.4, 1.6])).tolist(), d.tolist(), np.linspace(0, 40, 30),
          lambda z, a: 2.4 + 0.6 * min(z / 4, 1), mat_plastic("eptH", (0.92, 0.93, 0.95, 1)))
    pts = {"tip": tip.tolist(), "paste": blob.tolist(), "edge": labial_point(M, 0.97).tolist(), "cej": labial_point(M, 0.02).tolist()}
    tgt = (M.xc, p[1], M.top * 0.55)
    cam = cam11(sc, tgt, ortho=17.0)
    rig(sc, tgt, 60)
    save(sc, cam, name, pts)
    A.render(sc, os.path.join(OUT, name + ".png"))


def bite(name="c2_bite"):
    from tissue3 import Tooth26
    sc = fresh(1500, 1300)
    M = Tooth26(D26)
    me = sdf_mesh("tooth", M.St, M.o, M.st, lambda q: M.colour(q))
    link(sc, me, mat_tooth3(), "tooth")
    # highest point of the mesiobuccal cusp: top voxels in the mesial-buccal quadrant
    idx = np.argwhere(M.tooth)
    pts_ = M.o + idx * M.st
    q = pts_[(pts_[:, 0] * M.MS > 0.8) & (pts_[:, 1] < -0.8)]
    cusp = q[np.argmax(q[:, 2])]
    cup = lathe("cup", (cusp + np.array([0, 0, 0.25])).tolist(), (0, 0, 1), np.linspace(0, 3.2, 24),
                lambda z, a: 0.75 + 0.6 * z, mat_plastic("slooth", (0.98, 0.78, 0.15, 1), rough=0.3))
    stem = lathe("stem", (cusp + np.array([0, 0, 3.4])).tolist(), (0.0, -0.45, 1), np.linspace(0, 26, 20),
                 lambda z, a: 1.3, mat_plastic("slooth2", (0.98, 0.78, 0.15, 1), rough=0.3))
    tgt = (float(cusp[0]) - 1.5, float(cusp[1]) + 1.5, float(cusp[2]) - 3.5)
    cam = A.camera(sc, Vector(tgt) + Vector((0.6, -1.0, 0.55)).normalized() * 200, Vector(tgt), up=(0, 0, 1), ortho=19.0)
    rig(sc, tgt, 60)
    save(sc, cam, name, {"cusp": cusp.tolist(), "cup": (cusp + np.array([0, 0, 2.0])).tolist()})
    A.render(sc, os.path.join(OUT, name + ".png"))


JOBS = {"c2_cold_ok": lambda: cold("c2_cold_ok", 0.5), "c2_cold_bad": lambda: cold("c2_cold_bad", 0.1, bad=True),
        "c2_ept": ept, "c2_bite": bite}
for nm, fn in JOBS.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
