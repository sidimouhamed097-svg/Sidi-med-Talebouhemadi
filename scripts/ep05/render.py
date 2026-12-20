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
from mathutils import Vector

args = sys.argv[1:]
MESH, SHOTS, OUT = args[0], args[1], args[2]


def opt(name, default):
    if name in args:
        return args[args.index(name) + 1]
    return default


RES = float(opt("--res", "1.0"))
SAMPLES = int(opt("--samples", "64"))
FRAMES = opt("--frames", None)

# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 6
scene.render.resolution_x = int(1080 * RES)
scene.render.resolution_y = int(1920 * RES)
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.render.threads_mode = "AUTO"
scene.render.use_persistent_data = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.015

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.012, 0.02, 0.035, 1)
bg.inputs[1].default_value = 0.6


def area(name, loc, rot, size, color, power):
    d = bpy.data.lights.new(name, "AREA")
    d.shape = "RECTANGLE"
    d.size, d.size_y = size
    d.color = color
    d.energy = power
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = rot
    scene.collection.objects.link(o)
    return o


# soft studio: warm key upper-left-front, teal rim behind, cool fill low
KEY = area("key", (-6, -7, 9), (math.radians(40), 0, math.radians(-35)), (6, 4), (1.0, 0.9, 0.78), 2600)
RIM = area("rim", (5, 8, 5), (math.radians(-60), 0, math.radians(150)), (5, 3), (0.5, 0.95, 0.9), 2200)
FILL = area("fill", (2, -6, -4), (math.radians(120), 0, math.radians(20)), (6, 6), (0.6, 0.7, 1.0), 450)

cam_data = bpy.data.cameras.new("cam")
cam_data.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.dof.use_dof = True

# ------------------------------------------------------------------ materials
def nodes_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    return m, nt, bsdf


def vcol(nt):
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Col"
    return c


def bump(nt, bsdf, height_socket, strength, distance=0.01):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, b.inputs["Height"])
    nt.links.new(b.outputs[0], bsdf.inputs["Normal"])
    return b


def noise(nt, scale, detail=4.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    return n


def mat_enamel(name="enamel", sss=0.45):
    m, nt, b = nodes_mat(name)
    c = vcol(nt)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.82, 0.6)
    b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["IOR"].default_value = 1.62
    b.inputs["Coat Weight"].default_value = 0.45
    b.inputs["Coat Roughness"].default_value = 0.14
    # micro texture: fine enamel surface + faint growth lines (perikymata) around the crown
    n = noise(nt, 140.0, 6.0)
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 60.0
    w.inputs["Distortion"].default_value = 2.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(w.outputs["Fac"], mix.inputs[0])
    mix.inputs[1].default_value = 0.35
    nt.links.new(n.outputs["Fac"], mix.inputs[2])
    bump(nt, b, mix.outputs[0], 0.08, 0.004)
    # subtle optical mottling of enamel (translucency variation)
    mn = noise(nt, 18.0, 5.0)
    mr = nt.nodes.new("ShaderNodeValToRGB")
    mr.color_ramp.elements[0].color = (0.93, 0.93, 0.92, 1)
    mr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(mn.outputs["Fac"], mr.inputs[0])
    mm = nt.nodes.new("ShaderNodeMix")
    mm.data_type = "RGBA"
    mm.blend_type = "MULTIPLY"
    mm.inputs["Factor"].default_value = 1.0
    nt.links.new(c.outputs[0], mm.inputs["A"])
    nt.links.new(mr.outputs[0], mm.inputs["B"])
    nt.links.new(mm.outputs["Result"], b.inputs["Base Color"])
    return m


def mat_gum():
    """Gingiva: stippled, pale-coral attached gingiva above the mucogingival line, redder, glossier
    alveolar mucosa with fine vessels below; wet clear-coat; subsurface scattering."""
    m, nt, b = nodes_mat("gum")
    c = vcol(nt)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # mucogingival junction (wavy) at z ≈ -0.38
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
    zz = nt.nodes.new("ShaderNodeMath")
    zz.operation = "MULTIPLY_ADD"
    nt.links.new(wn.outputs["Fac"], zz.inputs[0])
    zz.inputs[1].default_value = 0.12
    nt.links.new(sep.outputs["Z"], zz.inputs[2])
    mgj = nt.nodes.new("ShaderNodeMapRange")
    mgj.inputs["From Min"].default_value = -0.5
    mgj.inputs["From Max"].default_value = -0.36
    nt.links.new(zz.outputs[0], mgj.inputs["Value"])  # 0 = mucosa, 1 = attached gingiva
    # vessels: thin dark-red streaks from a stretched noise
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 2.0, 9.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    vn = nt.nodes.new("ShaderNodeTexNoise")
    vn.inputs["Scale"].default_value = 6.0
    vn.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs[0], vn.inputs["Vector"])
    vr = nt.nodes.new("ShaderNodeValToRGB")
    vr.color_ramp.elements[0].position = 0.485
    vr.color_ramp.elements[0].color = (0.66, 0.2, 0.22, 1)
    vr.color_ramp.elements[1].position = 0.5
    vr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(vn.outputs["Fac"], vr.inputs[0])
    att = nt.nodes.new("ShaderNodeMix")
    att.data_type = "RGBA"
    att.inputs["A"].default_value = (0.84, 0.36, 0.37, 1)  # alveolar mucosa
    att.inputs["B"].default_value = (0.93, 0.55, 0.53, 1)  # attached gingiva (coral pink)
    nt.links.new(mgj.outputs[0], att.inputs["Factor"])
    ves = nt.nodes.new("ShaderNodeMix")
    ves.data_type = "RGBA"
    ves.blend_type = "MULTIPLY"
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 0.45
    nt.links.new(mgj.outputs[0], inv.inputs[1])
    nt.links.new(inv.outputs[0], ves.inputs["Factor"])
    nt.links.new(att.outputs["Result"], ves.inputs["A"])
    nt.links.new(vr.outputs[0], ves.inputs["B"])
    # blotchy natural variation + the mesh colour (marginal gingiva lighter)
    n = noise(nt, 14.0, 3.0)
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.86, 0.78, 0.8, 1)
    cr.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1)
    nt.links.new(n.outputs["Fac"], cr.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMix")
    m1.data_type = "RGBA"
    m1.blend_type = "MULTIPLY"
    m1.inputs["Factor"].default_value = 1.0
    nt.links.new(ves.outputs["Result"], m1.inputs["A"])
    nt.links.new(cr.outputs[0], m1.inputs["B"])
    m2 = nt.nodes.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.blend_type = "OVERLAY"
    m2.inputs["Factor"].default_value = 0.35
    nt.links.new(m1.outputs["Result"], m2.inputs["A"])
    nt.links.new(c.outputs[0], m2.inputs["B"])
    nt.links.new(m2.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.7
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.3, 0.2)
    b.inputs["Subsurface Scale"].default_value = 0.1
    b.inputs["Roughness"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = 0.75
    b.inputs["Coat Roughness"].default_value = 0.06
    # stippling on attached gingiva only (orange-peel), smooth mucosa
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 42.0
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    fn = noise(nt, 90.0, 4.0)
    st = nt.nodes.new("ShaderNodeMath")
    st.operation = "MULTIPLY_ADD"
    nt.links.new(fn.outputs["Fac"], st.inputs[0])
    st.inputs[1].default_value = 0.3
    nt.links.new(v.outputs["Distance"], st.inputs[2])
    sm = nt.nodes.new("ShaderNodeMath")
    sm.operation = "MULTIPLY"
    nt.links.new(st.outputs[0], sm.inputs[0])
    nt.links.new(mgj.outputs[0], sm.inputs[1])
    bump(nt, b, sm.outputs[0], 0.35, 0.006)
    return m


def mat_bone():
    m, nt, b = nodes_mat("bone")
    c = vcol(nt)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 18.0
    v.inputs["Randomness"].default_value = 1.0
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 30.0
    nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    nt.links.new(n.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.25
    nt.links.new(v.outputs["Distance"], add.inputs[2])
    cr = nt.nodes.new("ShaderNodeValToRGB")  # marrow spaces (dark, warm) vs trabeculae (ivory)
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[0].color = (0.32, 0.12, 0.08, 1)
    cr.color_ramp.elements[1].position = 0.42
    cr.color_ramp.elements[1].color = (0.86, 0.78, 0.64, 1)
    nt.links.new(add.outputs[0], cr.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.75
    nt.links.new(c.outputs[0], mix.inputs["A"])
    nt.links.new(cr.outputs[0], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.78
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.4)
    b.inputs["Subsurface Scale"].default_value = 0.03
    bump(nt, b, add.outputs[0], 0.25, 0.01)
    return m


def mat_section(name, rough, sss):
    """cut faces of tissue (vertex-coloured histology): matte, a faint wet sheen, a fine surface grain"""
    m, nt, b = nodes_mat(name)
    c = vcol(nt)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.15 + 0.4 * sss
    b.inputs["Coat Roughness"].default_value = 0.2
    if sss > 0:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.25)
        b.inputs["Subsurface Scale"].default_value = 0.02
    n = noise(nt, 220.0, 6.0)
    bump(nt, b, n.outputs["Fac"], 0.12, 0.003)
    return m


def mat_plaque():
    m, nt, b = nodes_mat("plaque")
    c = vcol(nt)
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.75
    b.inputs["Subsurface Weight"].default_value = 0.3
    b.inputs["Subsurface Scale"].default_value = 0.01
    n = noise(nt, 260.0, 8.0)
    bump(nt, b, n.outputs["Fac"], 0.4, 0.004)
    return m


def mat_sealant():
    m, nt, b = nodes_mat("sealant")
    b.inputs["Base Color"].default_value = (0.95, 0.96, 0.93, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["IOR"].default_value = 1.52
    b.inputs["Transmission Weight"].default_value = 0.55
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.03
    b.inputs["Emission Color"].default_value = (0.25, 0.55, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.0
    return m


def mat_glow(color):
    m = bpy.data.materials.new("glow")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = color
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "MULTIPLY"
    pw.inputs[1].default_value = 1.0
    sharp = nt.nodes.new("ShaderNodeMath")  # a thin rim, not a veil over the tooth
    sharp.operation = "POWER"
    sharp.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs["Facing"], sharp.inputs[0])
    nt.links.new(sharp.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m["strength_node"] = pw.name
    m["emission_node"] = em.name
    return m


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
_lib = {}


def mesh(name):
    if name in _lib:
        return _lib[name]
    p = os.path.join(MESH, name + ".ply")
    bpy.ops.wm.ply_import(filepath=p)
    o = bpy.context.selected_objects[0]
    bpy.ops.object.shade_smooth()
    o.data.name = name
    _lib[name] = o.data
    bpy.data.objects.remove(o)
    return _lib[name]


_objs = []


_glowdata = {}


def place(name, data, mat, loc=(0, 0, 0), rotz=0.0, mirror=False, scale=1.0, holdout=False):
    if mat in (M_GLOW, M_GLOW_T):  # a separate copy: materials live on the mesh data
        if data.name not in _glowdata:
            _glowdata[data.name] = data.copy()
        data = _glowdata[data.name]
    o = bpy.data.objects.new(name, data)
    scene.collection.objects.link(o)
    o.data.materials.clear()
    o.data.materials.append(mat)
    o.location = loc
    o.rotation_euler = (0, 0, rotz)
    o.scale = (-scale if mirror else scale, scale, scale)
    _objs.append(o)
    return o


def clear_objs():
    for o in _objs:
        bpy.data.objects.remove(o)
    _objs.clear()


PL = json.load(open(os.path.join(MESH, "placements.json")))
PLACES = {p["id"]: p for p in PL["places"]}
GERMS = PL["germs"]


def to_b(p):  # three.js (x, y, z) → Blender (x, -z, y)
    return (p[0], -p[2], p[1])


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
    c = st["cam"]
    pos = Vector(to_b(c["pos"]))
    look = Vector(to_b(c["look"]))
    cam.location = pos
    cam.rotation_euler = (look - pos).to_track_quat("-Z", "Y").to_euler()
    cam_data.angle_y = math.radians(c.get("fov", 20))
    cam_data.dof.focus_distance = c.get("focus", (look - pos).length)
    cam_data.dof.aperture_fstop = c.get("fstop", 0.5)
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
os.makedirs(OUT, exist_ok=True)
lo, hi = 0, len(shots)
if FRAMES:
    a, b = FRAMES.split(":")
    lo, hi = int(a), min(int(b), len(shots))
for i in range(lo, hi):
    st = shots[i]
    if st is None:
        continue
    fn = os.path.join(OUT, st.get("name", f"f{i:04d}") + ".png")
    if os.path.exists(fn) and "--force" not in args:
        continue
    apply_state(st)
    scene.render.filepath = fn
    bpy.ops.render.render(write_still=True)
    print("rendered", fn, flush=True)
