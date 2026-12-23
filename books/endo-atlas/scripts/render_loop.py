"""ENDODONTİ KLİNİK ATLASI · book · manual (syringe–cannula–wire) loop technique, LABORATORY / TRAINING MODEL plates.
Original 3D (no third-party imagery). Dimensions in mm; parts drawn to typical sizes, the loop region enlarged in
the macro plates (scale bar on the page).

  loop_mat        materials: 1 ml syringe, 27 G cannula (metal), stainless ligature-type wire (spool), mosquito-free
  loop_p1..p4     preparation, macro: p1 bevelled vs blunted cannula tip · p2 doubled wire threaded tip → hub ·
                  p3 loop formed and bent to the canal axis · p4 assembled device, wire ends fixed to the plunger
  loop_open / loop_tight   mechanism: loop around the exposed fragment head (open) → cinched below the head
  blk_s1..s5      transparent resin block (curved canal): s1 fragment in canal · s2 staging platform + trough
                  (head exposed) · s3 loop over the head · s4 loop tightened · s5 fragment withdrawn
  blk_f1..f3      failures: f1 fragment beyond the curve (no straight access) · f2 loop on an unexposed head slips
                  off · f3 fragment pushed apically by the cannula

python render_loop.py <outDir> [--samples 128] [--scale 1] [--only a,b]
"""
import json
import math
import os
import sys

args = sys.argv[1:]
OUT = args[0]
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
from materials_clinical import mat_plastic, mat_rubber  # noqa: E402
from tissue3 import _mat, mat_metal3, studio_world  # noqa: E402


# ---------------------------------------------------------------- materials
def mat_glass(name="resin", ior=1.49, tint=(0.97, 0.99, 1.0), rough=0.03):
    m, nt, b = _mat(name)
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    b.inputs["Roughness"].default_value = rough
    return m


def mat_dye():
    """canal space of a training block filled with red dye solution"""
    m, nt, b = _mat("dye")
    b.inputs["Base Color"].default_value = (0.98, 0.6, 0.58, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = 1.33
    b.inputs["Roughness"].default_value = 0.05
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.95, 0.25, 0.22, 1)
    vol.inputs["Density"].default_value = 0.18
    nt.links.new(vol.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def mat_clear_plastic():
    return mat_glass("pp", 1.46, (0.96, 0.97, 0.98), 0.12)


# ---------------------------------------------------------------- geometry helpers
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


def tube(name, path, rfun, mat, m=32, caps=True, closed=False):
    """tube along path; rfun(s) radius at arc length s"""
    p = np.asarray(path, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t, N, B = _frames(np.vstack([p, p[-1] + (p[-1] - p[-2])]) if len(p) > 2 else p)
    t, N, B = t[:len(p)], N[:len(p)], B[:len(p)]
    V, F = [], []
    for i in range(len(p)):
        r = rfun(s[i])
        for k in range(m):
            a = 2 * math.pi * k / m
            V.append(p[i] + r * (math.cos(a) * N[i] + math.sin(a) * B[i]))
    L = len(p)
    rng = range(L) if closed else range(L - 1)
    for i in rng:
        j = (i + 1) % L
        for k in range(m):
            F.append((i * m + k, i * m + (k + 1) % m, j * m + (k + 1) % m, j * m + k))
    if caps and not closed:
        V += [p[0], p[-1]]
        c0, c1 = len(V) - 2, len(V) - 1
        for k in range(m):
            F.append((c0, (k + 1) % m, k))
            F.append((c1, (L - 1) * m + k, (L - 1) * m + (k + 1) % m))
    return mesh(name, V, F, mat)


def box(name, c, size, mat, bevel=0.3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    md = o.modifiers.new("b", "BEVEL")
    md.width = bevel
    md.segments = 5
    o.data.materials.append(mat)
    return o


def fragment(name, top, axis, length, d_top, mat, pitch=1.6):
    """separated NiTi fragment: S-section, 2 helical flutes, flat fractured top. top = coronal end; axis points apically"""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a0 = np.array([0, 0, 1.0]) if abs(axis[2]) < 0.9 else np.array([1.0, 0, 0])
    n = np.cross(axis, a0); n /= np.linalg.norm(n)
    b = np.cross(axis, n)
    m, V, F = 36, [], []
    zs = np.linspace(0, length, 120)
    for z in zs:
        r = max(d_top / 2 - 0.03 * z, 0.08)  # .06 taper toward the tip
        tw = z * 2 * math.pi / pitch
        for k in range(m):
            a = 2 * math.pi * k / m
            rr = r * (0.55 + 0.45 * abs(math.cos(a - tw)) ** 1.5)
            V.append(np.asarray(top) + axis * z + rr * (math.cos(a) * n + math.sin(a) * b))
    L = len(zs)
    for i in range(L - 1):
        for k in range(m):
            F.append((i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k))
    V += [np.asarray(top), np.asarray(top) + axis * length]
    c0, c1 = len(V) - 2, len(V) - 1
    for k in range(m):
        F.append((c0, (k + 1) % m, k))
        F.append((c1, (L - 1) * m + k, (L - 1) * m + (k + 1) % m))
    return mesh(name, V, F, mat)


def wire_path(pts, n=400):
    """smooth Catmull-Rom through control points"""
    P = np.asarray(pts, float)
    P = np.vstack([P[0], P, P[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, max(4, n // (len(P) - 3)), endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return resample(np.array(out), 0.01)


# ---------------------------------------------------------------- device parts
WIRE_R = 0.05  # 0.1 mm wire (drawn); real wires are chosen to pass doubled through the cannula lumen
NEEDLE_OD, NEEDLE_ID = 0.41, 0.21  # 27 G


def cannula(name, tip, direction, length, blunt=True, mat=None):
    """27 G hypodermic cannula: hollow steel tube; blunt (bevel ground off) or with its original bevel"""
    d = np.asarray(direction, float) / np.linalg.norm(direction)
    ro, ri = NEEDLE_OD / 2, NEEDLE_ID / 2
    a0 = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    n = np.cross(d, a0); n /= np.linalg.norm(n)
    b = np.cross(d, n)
    m, V, F = 48, [], []
    bev = 0 if blunt else 1.2  # bevel length (mm)
    zs = np.concatenate([np.linspace(0, bev, 30, endpoint=False), np.linspace(bev, length, 40)]) if bev else np.linspace(0, length, 40)
    rings = []
    for z in zs:
        ring_o, ring_i = [], []
        for k in range(m):
            a = 2 * math.pi * k / m
            u = math.cos(a)
            zz = max(z, bev * (1 - u) / 2) if bev else z
            ring_o.append(np.asarray(tip) - d * zz + ro * (u * n + math.sin(a) * b))
            ring_i.append(np.asarray(tip) - d * zz + ri * (u * n + math.sin(a) * b))
        rings.append((ring_o, ring_i))
    for ro_, ri_ in rings:
        V += ro_
    off = len(V)
    for ro_, ri_ in rings:
        V += ri_
    L = len(zs)
    for i in range(L - 1):
        for k in range(m):
            k2 = (k + 1) % m
            F.append((i * m + k, i * m + k2, (i + 1) * m + k2, (i + 1) * m + k))
            F.append((off + i * m + k2, off + i * m + k, off + (i + 1) * m + k, off + (i + 1) * m + k2))
    for k in range(m):  # tip annulus
        k2 = (k + 1) % m
        F.append((off + k, off + k2, k2, k))
    return mesh(name, V, F, mat or mat_metal3("needle", "steel"))


def syringe(base, direction, mats, plunger_out=6.0):
    """1 ml syringe: clear barrel (Ø 6.5), plunger with black rubber stopper, translucent Luer hub; base = hub tip"""
    pp, rub, white, hubm = mats
    d = np.asarray(direction, float) / np.linalg.norm(direction)
    hub = lathe("hub", base, d, np.linspace(0, 9, 30), lambda z, a: 0.55 + 0.9 * min(z / 6, 1) + (0.35 if z > 7.5 else 0), hubm)
    barrel = lathe("barrel", np.asarray(base) + d * 9, d, np.linspace(0, 58, 60),
                   lambda z, a: (1.5 + 1.75 * min(z / 3, 1)) if z < 56 else 4.6, pp)
    stop = lathe("stopper", np.asarray(base) + d * (20 + plunger_out), d, np.linspace(0, 4, 20),
                 lambda z, a: 3.05 if 0.6 < z < 3.4 else 2.85, rub)
    rod = lathe("rod", np.asarray(base) + d * (24 + plunger_out), d, np.linspace(0, 48, 20), lambda z, a: 1.1, white)
    flange = lathe("thumb", np.asarray(base) + d * (72 + plunger_out), d, np.linspace(0, 1.2, 6), lambda z, a: 4.2, white)
    return d


def fresh(w, h):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = A.scene(int(w * SCALE), int(h * SCALE), SAMPLES)
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.view_settings.exposure = -0.3
    studio_world(sc, 0.6)
    return sc


def rig(sc, t, d=60.0, k=1.0):
    t = Vector(t)
    _rig(sc, t, d, k)
    for o in sc.collection.objects:
        if o.type == "LIGHT":
            o.visible_camera = False


def _rig(sc, t, d, k):
    A.area(sc, "key", t + Vector((-0.5, -0.7, 0.75)) * d, t, d * 0.4, (1.0, 0.96, 0.9), 9000 * k * (d / 60) ** 2)
    A.area(sc, "fill", t + Vector((0.8, -0.5, 0.2)) * d, t, d * 0.9, (0.88, 0.93, 1.0), 2500 * k * (d / 60) ** 2)
    A.area(sc, "rim", t + Vector((0.2, 0.9, 0.5)) * d, t, d * 0.25, (0.85, 0.93, 1.0), 6000 * k * (d / 60) ** 2)


def save(sc, cam, name, pts, extra=None):
    js = {"size": [sc.render.resolution_x, sc.render.resolution_y],
          "anchors": {k: A.project(sc, cam, [v])[0] for k, v in pts.items()}}
    js.update(extra or {})
    json.dump(js, open(os.path.join(OUT, name + ".json"), "w"), indent=1)


def go(sc, name):
    A.render(sc, os.path.join(OUT, name + ".png"))


# ---------------------------------------------------------------- loop geometry (local: fragment head at origin)
def loop_pts(tip, d_needle, centre, radius, normal, n=64, tight=False):
    """wire: leaves the cannula lumen (two legs side by side), runs to the loop, circles `centre` in the plane
    with `normal`, returns into the lumen. Returns one closed-ish polyline (leg1 → loop → leg2)."""
    tip = np.asarray(tip, float); c = np.asarray(centre, float)
    nrm = np.asarray(normal, float) / np.linalg.norm(normal)
    dn = np.asarray(d_needle, float) / np.linalg.norm(d_needle)
    e1 = c - tip; e1 -= nrm * (e1 @ nrm); e1 /= np.linalg.norm(e1)  # from loop centre back toward the cannula
    e2 = np.cross(nrm, e1)
    side = e2 * 0.055
    inside = [tip - dn * 1.5 + side, tip - dn * 0.5 + side, tip + side, tip + dn * 0.12 + side]
    # ring starts/ends at the cannula side of the circle
    ring = [c - e1 * radius * math.cos(a) + e2 * radius * math.sin(a) for a in np.linspace(0.3, 2 * math.pi - 0.3, n)]
    back = [tip + dn * 0.12 - side, tip - side, tip - dn * 0.5 - side, tip - dn * 1.5 - side]
    return wire_path(inside + ring + back, 600)


# ================================================================ PLATES
def p_materials():
    sc = fresh(2000, 1100)
    pp, rub, white, hubm = mat_clear_plastic(), mat_rubber("rub", (0.03, 0.03, 0.035, 1)), mat_plastic("wh", (0.93, 0.93, 0.92, 1)), mat_glass("hub", 1.46, (0.95, 0.9, 0.75), 0.25)
    steel = mat_metal3("st", "steel")
    # syringe (left, pointing +x), needle with hub cap removed (middle), wire spool (right)
    syringe((-36, 14, 4.7), (1, 0, 0), (pp, rub, white, hubm), plunger_out=0)
    lathe("hub2", (-14, -2, 1.5), (1, 0, 0), np.linspace(0, 9, 30), lambda z, a: 0.6 + 0.9 * min(z / 6, 1) + (0.35 if z > 7.5 else 0), hubm)
    cannula("cn", (-30, -2, 1.5), (-1, 0, 0), 16.5, blunt=False, mat=steel)
    # spool of wire: tight helix on a plastic reel
    lathe("reel", (30, -16, 0), (0, 0, 1), np.linspace(0, 6, 20), lambda z, a: 7.5 if (z < 0.8 or z > 5.2) else 5.0, mat_plastic("reel", (0.2, 0.35, 0.6, 1)))
    hel = [(30 + 5.1 * math.cos(t), -16 + 5.1 * math.sin(t), 0.9 + 4.2 * t / (2 * math.pi * 30)) for t in np.linspace(0, 2 * math.pi * 30, 3000)]
    tube("coil", hel, lambda s: 0.08, steel, m=10)
    tail = wire_path([(35.1, -16, 3), (38, -18, 0.1), (20, -24, 0.1), (5, -20, 0.1)], 200)
    tube("tail", tail, lambda s: 0.08, steel, m=10)
    cam = A.camera(sc, Vector((0, -150, 130)), Vector((0, -2, 0)), up=(0, 0, 1), ortho=100)
    rig(sc, (0, -2, 0), 120, 1.0)
    fm = mat_plastic("floor", (0.12, 0.13, 0.15, 1), rough=0.75)
    fm.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 0.0  # no mirror of the key light
    box("floor", (0, 0, -0.6), (400, 400, 1), fm, bevel=0)
    save(sc, cam, "loop_mat", {"syringe": (0, 14, 5), "needle": (-22, -2, 1.5), "hub": (-9, -2, 2), "wire": (30, -16, 6)})
    go(sc, "loop_mat")


def macro_scene(w=1400, h=1100):
    sc = fresh(w, h)
    return sc, mat_metal3("needle", "steel"), mat_metal3("wire", "steel")


def p_prep1():
    """bevelled (original) vs blunted cannula tip, macro"""
    sc, steel, _ = macro_scene()
    cannula("bev", (0, -0.9, 0), (0.3, 0, 1), 6, blunt=False, mat=steel)
    cannula("blunt", (0, 0.9, 0), (-0.3, 0, 1), 6, blunt=True, mat=steel)
    cam = A.camera(sc, Vector((14, -3, 6)), Vector((0, 0, -1.6)), up=(0, 0, 1), ortho=5.2)
    rig(sc, (0, 0, -1), 30)
    save(sc, cam, "loop_p1", {"bev": (0, -0.9, 0), "blunt": (0, 0.9, 0)})
    go(sc, "loop_p1")


def p_prep2():
    """doubled wire: both free ends pushed into the blunt tip and through the lumen toward the hub"""
    sc, steel, wm = macro_scene()
    d = np.array([0, 0, 1.0])
    cannula("cn", (0, 0, 0), d, 7, mat=steel)
    pts_in = wire_path([(0.055, 0, -5), (0.055, 0, 0.2), (0.4, 0, 1.6), (1.6, 0, 2.6), (2.4, 0, 2.0), (2.2, 0, 1.0), (1.2, 0, 0.5), (-0.055, 0, 0.15), (-0.055, 0, -5)], 600)
    tube("wire", pts_in, lambda s: WIRE_R, wm, m=12)
    cam = A.camera(sc, Vector((3, -16, 2)), Vector((0.9, 0, -0.2)), up=(0, 0, 1), ortho=8.0)
    rig(sc, (0.5, 0, 0), 30)
    save(sc, cam, "loop_p2", {"tip": (0, 0, 0), "bight": (1.9, 0, 2.4), "lumen": (0, 0, -3.5)})
    go(sc, "loop_p2")


def p_prep3():
    """loop drawn down to ≈ 1 mm and bent ≈ 90° to the cannula so its plane faces the canal axis"""
    sc, steel, wm = macro_scene()
    dn = np.array([0, 0, 1.0])
    cannula("cn", (0, 0, 0), dn, 7, mat=steel)
    w = loop_pts((0, 0, 0), dn, (0.75, 0, 0.35), 0.5, (0.25, 0, 1))
    tube("wire", w, lambda s: WIRE_R, wm, m=12)
    cam = A.camera(sc, Vector((5, -12, 7)), Vector((0.4, 0, -0.5)), up=(0, 0, 1), ortho=4.2)
    rig(sc, (0.4, 0, 0), 30)
    save(sc, cam, "loop_p3", {"tip": (0, 0, 0), "loop": (1.25, 0, 0.47)})
    go(sc, "loop_p3")


def p_prep4():
    """assembled device: wire ends run through the hub and barrel, wound on the plunger rod: retracting the plunger
    pulls the ends and closes the loop"""
    sc = fresh(2600, 800)
    pp, rub, white, hubm = mat_clear_plastic(), mat_rubber("rub", (0.03, 0.03, 0.035, 1)), mat_plastic("wh", (0.93, 0.93, 0.92, 1)), mat_glass("hub", 1.46, (0.95, 0.9, 0.75), 0.25)
    steel = mat_metal3("st", "steel")
    d = np.array([-1.0, 0, 0])
    syringe((-14.5, 0, 0), d, (pp, rub, white, hubm), plunger_out=4)
    cannula("cn", (0, 0, 0), (1, 0, 0), 14.6, mat=steel)
    w = loop_pts((0, 0, 0), (1, 0, 0), (0.7, 0, 0.45), 0.5, (0.2, 0, 1))
    tube("loop", w, lambda s: WIRE_R * 1.6, steel, m=10)
    # wire ends: through the hub and along the barrel wall (trapped by the stopper), out of the open rear end,
    # then wound on the plunger rod just in front of the thumb rest
    path = [(-14.5, 0.0, 0.0), (-18, -0.6, 0.4), (-24, -2.0, 1.2), (-30, -2.55, 1.45), (-60, -2.6, 1.5), (-72.5, -2.6, 1.5),
            (-76, -1.6, 0.9), (-80, -1.25, 0.3)]
    tube("wend", wire_path(path, 300), lambda s: 0.07, steel, m=10)
    turns = [(-80 - 0.25 * t / (2 * math.pi), 1.18 * math.cos(t), 1.18 * math.sin(t)) for t in np.linspace(0, 2 * math.pi * 6, 900)]
    tube("wrap", turns, lambda s: 0.07, steel, m=10)
    cam = A.camera(sc, Vector((-44, -70, 26)), Vector((-44, 0, 0)), up=(0, 0, 1), ortho=100)
    rig(sc, (-44, 0, 0), 100)
    save(sc, cam, "loop_p4", {"loop": (0.9, 0, 0.5), "cannula": (-6, 0, 0), "wrap": (-81, 0, 1.3), "plunger": (-66, 0, 1.1), "barrel": (-50, 0, 3.3)})
    go(sc, "loop_p4")


# ---------------------------------------------------------------- resin block with a curved canal
CANAL_TOP = np.array([0.0, 0.0, 10.0])  # = block top


def canal_path(n=300):
    """straight 9 mm, then a 35° curve (radius 6 mm) toward +x, then straight to 17.5 mm"""
    pts = [CANAL_TOP + np.array([0, 0, -z]) for z in np.linspace(0, 9, 90)]
    R, ang = 6.0, math.radians(35)
    c = np.array([R, 0, 0.0])
    for a in np.linspace(0, ang, 80)[1:]:
        pts.append(c + np.array([-R * math.cos(a), 0, -R * math.sin(a)]))
    t = np.array([math.sin(ang), 0, -math.cos(ang)])
    last = pts[-1]
    for s in np.linspace(0, 4.5, 50)[1:]:
        pts.append(last + t * s)
    return resample(np.array(pts), 0.02)


CP = canal_path()
CS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(CP, axis=0), axis=1))])


def at(s):
    i = int(np.clip(np.searchsorted(CS, s), 1, len(CP) - 1))
    tng = CP[i] - CP[i - 1]
    return CP[i], tng / np.linalg.norm(tng)


def canal_r(s, platform_to=None):
    """prepared canal: .04 taper from 0.25 mm at the end; staged: flared to 0.6 mm radius down to `platform_to`"""
    L = CS[-1]
    r = 0.125 + 0.02 * (L - s)
    if platform_to is not None and s <= platform_to:
        r = max(r, 0.62 - 0.02 * max(0, platform_to - 0.6 - s) * 0)  # uniform staging platform
    return r


def block_scene(name, frag_s, frag_len=4.0, platform=False, trough=False, loop=None, frag_shift=0.0, pulled=0.0,
                needle_push=False, w=1100, h=1500, view=None, ortho=None, tgt=None, extra_pts=None):
    sc = fresh(w, h)
    sc.render.film_transparent = False
    m, nt, b = _mat("backdrop")
    b.inputs["Base Color"].default_value = (0.9, 0.91, 0.93, 1)
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    b.inputs["Emission Strength"].default_value = 0.55
    view_ = np.array(view or (0.35, -1.0, 0.25), float); view_ /= np.linalg.norm(view_)
    bk = box("bd", (-view_ * 30).tolist(), (300, 300, 0.5), m, bevel=0)
    bk.rotation_euler = Vector(view_.tolist()).to_track_quat("Z", "Y").to_euler()
    box("block", (0, 0, 0.5), (10, 8, 19), mat_glass())
    head_s = frag_s + frag_shift
    pf = head_s - 0.05 if platform else None
    # trough: annular space cut around the fragment head (ultrasonic), 0.9 mm deep, wide enough for the open loop
    rf = lambda s: canal_r(s, pf) if not trough or s < head_s - 0.3 or s > head_s + 0.9 else max(canal_r(s, pf), 0.56 - 0.12 * max(0, s - head_s - 0.6) / 0.3)  # noqa: E731
    tube("canal", CP, rf, mat_dye(), m=40)
    top, ax = at(head_s)
    top = top - ax * pulled
    fragment("frag", top, ax, frag_len, 0.34, mat_metal3("niti", "niti"))
    pts = {"top": top.tolist(), "canal": at(2.0)[0].tolist(), "curve": at(10.5)[0].tolist(), "end": CP[-1].tolist()}
    if loop is not None:
        rad, tight = loop
        tip = top - ax * 1.0 + np.cross(ax, [0, 1.0, 0]) * 0.3  # cannula parallel to the canal, beside the head
        dn = ax.copy()
        c = top + ax * (0.3 if tight else -0.12)
        cannula("cn", tip, dn, 22, mat=mat_metal3("needle", "steel"))  # body runs coronally from the tip
        w_ = loop_pts(tip, dn, c, rad, ax)
        tube("wire", w_, lambda s: WIRE_R * 0.9, mat_metal3("wire", "steel"), m=10)
        pts["loop"] = c.tolist()
    if needle_push:
        cannula("cn", top - ax * 0.05, ax, 22, mat=mat_metal3("needle", "steel"))
    pts.update(extra_pts or {})
    view = view or (0.35, -1.0, 0.25)
    tgt = tgt if tgt is not None else (top + ax * (0.3 if (ortho or 7.5) < 4 else 1.2)).tolist()
    cam = A.camera(sc, Vector(tgt) + Vector(view).normalized() * 160, Vector(tgt), up=(0, 0, 1), ortho=ortho or 7.5)
    rig(sc, tgt, 50, 0.9)
    save(sc, cam, name, pts, {"head_s": head_s})
    go(sc, name)


S_OK = 4.0     # fragment head 4 mm below the orifice: whole fragment in the straight part
S_DEEP = 10.6  # fragment entirely around the curve

JOBS = {
    "loop_mat": p_materials, "loop_p1": p_prep1, "loop_p2": p_prep2, "loop_p3": p_prep3, "loop_p4": p_prep4,
    "loop_open": lambda: block_scene("loop_open", S_OK, platform=True, trough=True, loop=(0.4, False), ortho=3.6),
    "loop_tight": lambda: block_scene("loop_tight", S_OK, platform=True, trough=True, loop=(0.2, True), ortho=3.6),
    "blk_s1": lambda: block_scene("blk_s1", S_OK, ortho=20, tgt=(1.2, 0, 1.0), view=(0.2, -1, 0.15)),
    "blk_s2": lambda: block_scene("blk_s2", S_OK, platform=True, trough=True, ortho=6.5),
    "blk_s3": lambda: block_scene("blk_s3", S_OK, platform=True, trough=True, loop=(0.4, False), ortho=6.5),
    "blk_s4": lambda: block_scene("blk_s4", S_OK, platform=True, trough=True, loop=(0.2, True), ortho=6.5),
    "blk_s5": lambda: block_scene("blk_s5", S_OK, platform=True, trough=True, loop=(0.2, True), pulled=5.0, ortho=6.5,
                                  tgt=(at(S_OK)[0] - at(S_OK)[1] * 2.0).tolist()),
    "blk_f1": lambda: block_scene("blk_f1", S_DEEP, frag_len=3.0, ortho=20, tgt=(1.2, 0, 1.0), view=(0.2, -1, 0.15)),
    "blk_f2": lambda: block_scene("blk_f2", S_OK, platform=False, trough=False, loop=(0.3, True), ortho=6.5,
                                  extra_pts={"slip": (at(S_OK)[0] - at(S_OK)[1] * 0.2).tolist()}),
    "blk_f3": lambda: block_scene("blk_f3", S_OK, frag_shift=2.6, platform=True, needle_push=True, ortho=8.5),
}
for nm, fn in JOBS.items():
    if ONLY and nm not in ONLY.split(","):
        continue
    print("job", nm, flush=True)
    fn()
