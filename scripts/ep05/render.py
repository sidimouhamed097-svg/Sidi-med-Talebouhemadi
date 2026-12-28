"""
Ep05 · Blender/Cycles renderer for the procedural anatomy (meshes from scripts/ep05/export-meshes.ts).

Physically based look: subsurface enamel and gingiva, wet clear-coat, stippled gum, trabecular bone
shader, soft area lights, real depth of field. Renders transparent PNGs; Remotion composites them
over the navy backdrop with typography, subtitles and the voice.

Usage (Blender as a Python module, `pip install bpy`):
  python scripts/ep05/render.py <meshDir> <shots.json> <outDir> [--res 1.0] [--samples 64] [--frames a:b]
shots.json: a list of frame states (see `apply_state`).
"""
import json
import math
import os
import sys

import bpy

args = sys.argv[1:]
MESH, SHOTS, OUT = args[0], args[1], args[2]


def opt(name, default):
    if name in args:
        return args[args.index(name) + 1]
    return default


RES = float(opt("--res", "1.0"))
SAMPLES = int(opt("--samples", "64"))
FRAMES = opt("--frames", None)

# ------------------------------------------------------------------ the studio look (shared library)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio3d", "blender"))
from look import aim_camera, camera, light_rig, render_shots, setup_render, to_b  # noqa: E402
from materials import mat_bone, mat_enamel, mat_glow, mat_gum, mat_plaque, mat_sealant, mat_section  # noqa: E402
from meshlib import MeshLib  # noqa: E402

scene = setup_render(RES, SAMPLES)
KEY, RIM, FILL = light_rig(scene)
cam = camera(scene)

# ------------------------------------------------------------------ materials
M_PRIMARY = mat_enamel("enamelPrimary", 0.5)
M_PERM = mat_enamel("enamelPerm", 0.4)
M_GUM = mat_gum()
M_BONE = mat_bone()
M_PLAQUE = mat_plaque()
M_SECTION = mat_section("section", 0.62, 0.0)
M_SECTION_SOFT = mat_section("sectionSoft", 0.35, 0.12)
M_SEAL = mat_sealant()
M_GLOW = mat_glow((1.0, 0.72, 0.32, 1))
M_GLOW_T = mat_glow((0.3, 0.9, 0.8, 1))

# ------------------------------------------------------------------ meshes
LIB = MeshLib(MESH, scene)
mesh = LIB.mesh
clear_objs = LIB.clear


def place(name, data, mat, loc=(0, 0, 0), rotz=0.0, mirror=False, scale=1.0):
    return LIB.place(name, data, mat, loc, rotz, mirror, scale, separate=mat in (M_GLOW, M_GLOW_T))


PL = json.load(open(os.path.join(MESH, "placements.json")))
PLACES = {p["id"]: p for p in PL["places"]}
GERMS = PL["germs"]


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def stage6(age):
    k = lambda a, b: sstep(a, b, age)
    rise = -1.38 + 0.55 * k(3, 5) + 0.48 * k(5, 6) + 0.35 * k(6, 7)
    root = 1.3 * (0.02 + 0.98 * k(3.2, 9.5))
    return rise, root


ROOTS = [0.03, 0.2, 0.4, 0.6, 0.8, 1.0, 1.3]


def root_key(L):
    return min(ROOTS, key=lambda r: abs(r - L))


def tooth_loc(tid, dy=0.0, mirror=False):
    P = PLACES[tid]
    x, y, z = P["pos"]
    return ((-x if mirror else x), -z, y + dy), (-P["rotY"] if mirror else P["rotY"])


def set_glow(mat, strength):
    mat.node_tree.nodes[mat["strength_node"]].inputs[1].default_value = strength


# ------------------------------------------------------------------ states
def build_arch(st):
    rise, root = stage6(st.get("age", 6.0))
    glow = st.get("glow6", 0.0)
    for mirror in (False, True):
        for tid in ["A", "B", "C", "D", "E"]:
            loc, rz = tooth_loc(tid, 0, mirror)
            place(f"{tid}{mirror}", mesh(f"tooth_{tid}"), M_PRIMARY, loc, rz, mirror)
        loc, rz = tooth_loc("6", rise, mirror)
        place(f"6{mirror}", mesh(f"m6_{root_key(root):.2f}"), M_PERM, loc, rz, mirror)
        if glow > 0.01:
            place(f"6g{mirror}", mesh(f"m6_{root_key(root):.2f}"), M_GLOW, loc, rz, mirror, 1.04)
    set_glow(M_GLOW, 1.6 * glow)
    place("gum", mesh("gum"), M_GUM)


def build_section(st):
    rise, root = stage6(st.get("age", 6.0))
    for tid in ["C", "D", "E"]:
        loc, rz = tooth_loc(tid)
        place(f"cut{tid}", mesh(f"toothcut_{tid}"), M_PRIMARY, loc, rz)
    gg = st.get("glowGerms", 0.0)
    for g in GERMS:
        loc, rz = tooth_loc(g["id"])
        P = PLACES[g["id"]]
        c, s = math.cos(P["rotY"]), math.sin(P["rotY"])
        ox, oy, oz = g["off"]
        wx = P["pos"][0] + ox * c + oz * s
        wz = P["pos"][2] - ox * s + oz * c
        gl = (wx, -wz, oy)
        place(f"germ{g['id']}", mesh(f"germcut_{g['s']:.2f}"), M_PERM, gl, rz)
        if gg > 0.01:
            place(f"germg{g['id']}", mesh(f"germ_{g['s']:.2f}"), M_GLOW_T, gl, rz, False, 1.06)
    set_glow(M_GLOW_T, 1.4 * gg)
    loc, rz = tooth_loc("6", rise)
    # the 6 moves through its crypt: nudge its cut face just in front of the static section sheets
    fwd = 0.007
    loc6 = (loc[0] + fwd * math.sin(rz), loc[1] - fwd * math.cos(rz), loc[2])
    place("cut6", mesh(f"m6cut_{root_key(root):.2f}"), M_PERM, loc6, rz)
    if st.get("glow6", 0) > 0.01:
        place("cut6g", mesh(f"m6_{root_key(root):.2f}"), M_GLOW, loc, rz, False, 1.04)
        set_glow(M_GLOW, 1.4 * st["glow6"])
    op = 1 if st.get("open", 0) > 0.5 else 0
    back = (0.0, 0.0, 0.0)
    if os.path.exists(os.path.join(MESH, f"bonecap_{op}.ply")):
        place("bonecap", mesh(f"bonecap_{op}"), M_SECTION)
        place("gumcap", mesh("gumcap"), M_SECTION_SOFT)
        th = PLACES["E"]["rotY"]  # the solid shells step back behind the section sheets and the teeth
        back = (-0.03 * math.sin(th), 0.03 * math.cos(th), 0.0)
    place("bone", mesh(f"bone_{op}"), M_BONE, back)
    if back == (0.0, 0.0, 0.0):  # without section sheets the procedural gingiva shows its own cut
        place("gumcut", mesh("gumcut"), M_GUM)


def build_molar(st):
    rz = st.get("rotY", 0.0)
    place("m6", mesh("m6_1.30"), M_PERM, (0, 0, 0), rz)
    pq = st.get("plaque", 0.0)
    if pq > 0.01:
        q = min([0.25, 0.5, 0.75, 1.0], key=lambda a: abs(a - pq))
        place("plaque", mesh(f"plaque_{q:.2f}"), M_PLAQUE, (0, 0, 0), rz)
    fl = st.get("flow", -1)
    if fl >= 0:
        i = int(round(fl * 12))
        place("seal", mesh(f"seal_{i:02d}"), M_SEAL, (0, 0, 0), rz)
        cure = st.get("cure", 0.0)
        b = M_SEAL.node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value = 0.55 * (1 - cure) + 0.15 * cure
        b.inputs["Emission Strength"].default_value = st.get("blue", 0.0) * 2.5
    g = st.get("glow", 0.0)
    if g > 0.01:
        place("m6g", mesh("m6_1.30"), M_GLOW, (0, 0, 0), rz, False, 1.03)
        set_glow(M_GLOW, 1.4 * g)


def build_caries(st):
    i = int(round(st.get("caries", 0) * 6))
    place("cariescut", mesh(f"caries_{i}"), M_PERM, (0, 0, 0), st.get("rotY", 0.0))


def apply_state(st):
    clear_objs()
    {"arch": build_arch, "section": build_section, "molar": build_molar, "caries": build_caries}[st["scene"]](st)
    aim_camera(cam, st["cam"])
    # blue curing light (a real light at the occlusal surface)
    BL.data.energy = st.get("blue", 0.0) * 60
    BL.location = to_b(st.get("blueAt", [0, 1.4, 0]))


bd = bpy.data.lights.new("blue", "SPOT")
bd.color = (0.35, 0.55, 1.0)
bd.spot_size = math.radians(40)
bd.spot_blend = 0.6
bd.shadow_soft_size = 0.15
BL = bpy.data.objects.new("blue", bd)
BL.rotation_euler = (0, 0, 0)  # points down -Z
scene.collection.objects.link(BL)

shots = json.load(open(SHOTS))
lo, hi = 0, None
if FRAMES:
    a, b = FRAMES.split(":")
    lo, hi = int(a), int(b)
render_shots(scene, shots, OUT, apply_state, lo, hi, force="--force" in args)
