"""
Ep06 · Blender/Cycles renderer for «الألم المُحال» (referred dental pain), on the studio3d library.

One world (scripts/ep06/prep_ep06.py): the licensed Dundee permanent dentition in occlusion, the hero
molars 26 (the real source: inflamed pulp) and 36 (where the patient feels the pain; root-canal treated),
the trigeminal pathways (V2 maxillary, V3 mandibular, central root to the brainstem nucleus), and the
clinical test instruments (cold-test pellet in cotton pliers, mirror handle for percussion).

Usage: python scripts/ep06/render.py <meshDir> <shots.json> <outDir> [--res 1.0] [--samples 64] [--frames a:b]
Each shot (three.js frame for cameras and points) — see apply_state for the keys.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

args = sys.argv[1:]
MESH, SHOTS, OUT = args[0], args[1], args[2]


def opt(name, default):
    return args[args.index(name) + 1] if name in args else default


RES = float(opt("--res", "1.0"))
SAMPLES = int(opt("--samples", "64"))
FRAMES = opt("--frames", None)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "studio3d", "blender"))
from look import aim_camera, camera, light_rig, render_shots, setup_render, to_b  # noqa: E402
from materials import mat_enamel, mat_glow, nodes_mat  # noqa: E402
from materials_clinical import mat_cleared, mat_dyed_pulp, mat_rubber, mat_steel  # noqa: E402
from meshlib import MeshLib  # noqa: E402

scene = setup_render(RES, SAMPLES)
KEY, RIM, FILL = light_rig(scene)
cam = camera(scene)
LIB = MeshLib(MESH, scene)

# ------------------------------------------------------------------ materials
M_EN = mat_enamel("enamel", 0.4)
M_GHOST = mat_cleared("ghost", tint=(1.0, 0.97, 0.92, 1), density=0.03)
scene.cycles.transmission_bounces = 14
scene.cycles.max_bounces = 16
M_PULP = mat_dyed_pulp("pulp", (0.55, 0.05, 0.07, 1))
M_GP = mat_rubber("gp", (0.86, 0.36, 0.16, 1), 0.45)
PAIN_MATS = {}
M_GANG = mat_glow((0.45, 0.95, 0.88, 1))
M_NUC = mat_glow((1.0, 0.78, 0.4, 1))
M_GOLD = mat_glow((1.0, 0.74, 0.32, 1))
M_STEEL = mat_steel("steel", (0.86, 0.86, 0.88, 1), 0.32)


def set_glow(mat, s):
    """s 0…~2: rim coverage (clamped) and emission intensity"""
    nt = mat.node_tree.nodes
    nt[mat["strength_node"]].inputs[1].default_value = min(1.0, 0.5 * s)
    nt[mat["emission_node"]].inputs["Strength"].default_value = 0.6 + 1.4 * s


def pulp_emission_m(m, s):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.06, 1)
    b.inputs["Emission Strength"].default_value = s


def pulp_emission(s):
    b = M_PULP.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.16, 0.08, 1)
    b.inputs["Emission Strength"].default_value = s


def mat_nerve(name, base, pulse):
    """luminous nerve: a dim base colour + a travelling pulse at the attribute position (Col.R) = phase"""
    m, nt, b = nodes_mat(name)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.nodes.remove(b)
    col = nt.nodes.new("ShaderNodeVertexColor")
    col.layer_name = "Col"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(col.outputs[0], sep.inputs[0])
    # srgb-encoded attribute → approximately linear: use as-is, phases are authored in the same space
    d = nt.nodes.new("ShaderNodeMath")
    d.operation = "SUBTRACT"
    nt.links.new(sep.outputs[0], d.inputs[0])
    d.name = "phase"
    q = nt.nodes.new("ShaderNodeMath")
    q.operation = "DIVIDE"
    nt.links.new(d.outputs[0], q.inputs[0])
    q.inputs[1].default_value = 0.05
    q.name = "width"
    sq = nt.nodes.new("ShaderNodeMath")
    sq.operation = "MULTIPLY"
    nt.links.new(q.outputs[0], sq.inputs[0])
    nt.links.new(q.outputs[0], sq.inputs[1])
    ex = nt.nodes.new("ShaderNodeMath")
    ex.operation = "EXPONENT"
    neg = nt.nodes.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    nt.links.new(sq.outputs[0], neg.inputs[0])
    nt.links.new(neg.outputs[0], ex.inputs[0])
    amp = nt.nodes.new("ShaderNodeMath")
    amp.operation = "MULTIPLY"
    nt.links.new(ex.outputs[0], amp.inputs[0])
    amp.name = "amp"
    base_s = nt.nodes.new("ShaderNodeMath")
    base_s.operation = "ADD"
    nt.links.new(amp.outputs[0], base_s.inputs[0])
    base_s.name = "base"
    mixc = nt.nodes.new("ShaderNodeMix")
    mixc.data_type = "RGBA"
    nt.links.new(ex.outputs[0], mixc.inputs[0])
    mixc.inputs[6].default_value = base
    mixc.inputs[7].default_value = pulse
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mixc.outputs[2], em.inputs["Color"])
    nt.links.new(base_s.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.name = "vis"
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def nerve_set(m, vis, phase, amp, base=0.6, width=0.05):
    n = m.node_tree.nodes
    n["vis"].inputs[0].default_value = vis
    n["phase"].inputs[1].default_value = phase
    n["width"].inputs[1].default_value = width
    n["amp"].inputs[1].default_value = amp
    n["base"].inputs[1].default_value = base


M_V2 = mat_nerve("v2", (0.35, 0.85, 0.8, 1), (1.0, 0.3, 0.18, 1))
M_V3 = mat_nerve("v3", (0.35, 0.85, 0.8, 1), (1.0, 0.3, 0.18, 1))
M_ROOT = mat_nerve("root", (0.35, 0.85, 0.8, 1), (1.0, 0.72, 0.3, 1))


def mat_xray(gain=0.55):
    """illustrative radiograph look: emission ∝ facing (thicker centre bright, edges dark), additive"""
    m, nt, b = nodes_mat("xray")
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    nt.nodes.remove(b)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 0.7
    nt.links.new(inv.outputs[0], pw.inputs[0])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = gain
    nt.links.new(pw.outputs[0], k.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.86, 0.9, 0.92, 1)
    em.inputs["Strength"].default_value = 1.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(k.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


M_XR = mat_xray()
M_XRB = mat_xray(0.2)
M_HOLD = bpy.data.materials.new("holdout")
M_HOLD.use_nodes = True
_n = M_HOLD.node_tree
_n.nodes.remove(_n.nodes["Principled BSDF"])
_n.links.new(_n.nodes.new("ShaderNodeHoldout").outputs[0], _n.nodes["Material Output"].inputs[0])
M_XRGP = bpy.data.materials.new("xrgp")
M_XRGP.use_nodes = True
_b = M_XRGP.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = (0, 0, 0, 1)
_b.inputs["Emission Color"].default_value = (0.97, 0.98, 1.0, 1)
_b.inputs["Emission Strength"].default_value = 1.2

# ------------------------------------------------------------------ instruments (built once, shown per shot)
INSTR = {}


def _lathe(name, zs, rfun, mat, m=48):
    verts, faces = [], []
    for z in zs:
        for k in range(m):
            a = 2 * math.pi * k / m
            r = rfun(z, a)
            verts.append((r * math.cos(a), r * math.sin(a), z))
    L = len(zs)
    for i in range(L - 1):
        for k in range(m):
            p, q = i * m + k, i * m + (k + 1) % m
            faces.append((p, q, q + m, p + m))
    verts += [(0, 0, zs[0]), (0, 0, zs[-1])]
    c0, c1 = len(verts) - 2, len(verts) - 1
    for k in range(m):
        faces.append((c0, (k + 1) % m, k))
        faces.append((c1, (L - 1) * m + k, (L - 1) * m + (k + 1) % m))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def build_instruments():
    U = 1 / 11.0  # mm → units
    # mirror handle (percussion): Ø 6 mm knurled handle tapering to a Ø 2.2 mm shank; the butt end taps
    zs = np.linspace(0, 120, 220) * U

    def rm(z, a):
        zm = z / U
        if zm < 4:  # rounded butt end (the part that taps)
            return (3.0 * math.sqrt(max(0.0, 1 - ((4 - zm) / 4) ** 2)) * 0.98 + 0.02) * U
        if zm < 90:
            kn = 0.12 * (0.5 + 0.5 * math.cos(28 * a)) if 12 < zm < 80 else 0.0
            return (3.0 + kn) * U
        return (3.0 - 1.9 * min(1.0, (zm - 90) / 14)) * U

    mh = _lathe("mirrorHandle", zs, rm, M_STEEL, 64)
    INSTR["mirror"] = [mh]
    # cotton pliers: two slim beaks (Ø 1.2 → 0.6 mm) with a bend, holding a frosted cotton pellet
    beaks = []
    for side in (-1, 1):
        zs2 = np.linspace(0, 70, 120) * U
        b = _lathe(f"beak{side}", zs2, lambda z, a: (0.55 + 0.75 * min(1.0, z / U / 50)) * U, M_STEEL, 24)
        b.location.x = side * 1.7 * U
        b.rotation_euler = (0, -side * math.radians(2.2), 0)
        beaks.append(b)
    pel_me = bpy.data.meshes.new("pellet")
    import bmesh

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=2.6 * U)
    rng = np.random.default_rng(3)
    for v in bm.verts:  # fibrous, irregular cotton ball
        n = v.co.normalized()
        v.co = v.co * (1 + 0.12 * math.sin(9 * n.x + 4 * n.y) * math.cos(7 * n.z) + 0.05 * rng.standard_normal())
    bm.to_mesh(pel_me)
    bm.free()
    for p in pel_me.polygons:
        p.use_smooth = True
    m_cot, nt, bc = nodes_mat("cotton")
    bc.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1)
    bc.inputs["Roughness"].default_value = 0.85
    bc.inputs["Subsurface Weight"].default_value = 0.6
    bc.inputs["Subsurface Radius"].default_value = (0.6, 0.7, 0.9)
    bc.inputs["Coat Weight"].default_value = 0.0
    bc.inputs["Emission Color"].default_value = (0.55, 0.8, 1.0, 1)
    INSTR["cotton_mat"] = m_cot
    pel_me.materials.append(m_cot)
    pel = bpy.data.objects.new("pellet", pel_me)
    scene.collection.objects.link(pel)
    pel.location.z = -2.2 * U
    INSTR["pliers"] = beaks + [pel]
    for k in ("mirror", "pliers"):
        root = bpy.data.objects.new(k + "Root", None)
        scene.collection.objects.link(root)
        for o in INSTR[k]:
            o.parent = root
        INSTR[k + "Root"] = root
        for o in INSTR[k]:
            o.hide_render = True


build_instruments()


def place_instr(key, st):
    vis = st is not None
    for o in INSTR[key]:
        o.hide_render = not vis
    if not vis:
        return
    root = INSTR[key + "Root"]
    tip = Vector(to_b(st["tip"]))
    d = Vector(to_b(st["dir"])).normalized()  # from the tip back along the handle
    root.location = tip
    root.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    if key == "pliers":
        INSTR["cotton_mat"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = st.get("frost", 0.0) * 0.6


# ------------------------------------------------------------------ context materials (gingiva, bone, skin, skull, section)
def _fade(m, nt, shader_out, out):
    """insert a Mix(transparent, shader) named "fade" before the output (per-shot opacity)"""
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.name = "fade"
    mx.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(shader_out, mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def _out(nt):
    return [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]


def mat_gum6():
    """gingiva: vertex colour (attached coral / redder alveolar mucosa), stippling, wet coat, deep SSS"""
    m, nt, b = nodes_mat("gum6")
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Col"
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 9.0
    n.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.82, 0.74, 0.76, 1)
    cr.color_ramp.elements[1].color = (1.04, 1.0, 1.0, 1)
    nt.links.new(n.outputs["Fac"], cr.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(c.outputs[0], mul.inputs["A"])
    nt.links.new(cr.outputs[0], mul.inputs["B"])
    nt.links.new(mul.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.45
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.4, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.04
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.45
    b.inputs["Coat Roughness"].default_value = 0.1
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 60.0
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.25
    bm.inputs["Distance"].default_value = 0.004
    nt.links.new(v.outputs["Distance"], bm.inputs["Height"])
    nt.links.new(bm.outputs[0], b.inputs["Normal"])
    return _fade(m, nt, b.outputs[0], _out(nt))


def mat_cortical(name="cortical", col=(0.9, 0.84, 0.72, 1)):
    """cortical bone surface: ivory, matte, fine porosity (nutrient foramina) — not the marrow look"""
    m, nt, b = nodes_mat(name)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Subsurface Weight"].default_value = 0.2
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.7, 0.5)
    b.inputs["Subsurface Scale"].default_value = 0.05
    b.inputs["Coat Weight"].default_value = 0.08
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.inputs["Scale"].default_value = 45.0
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 6.0
    n.inputs["Detail"].default_value = 6.0
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "MULTIPLY_ADD"
    nt.links.new(n.outputs["Fac"], add.inputs[0])
    add.inputs[1].default_value = 0.6
    nt.links.new(v.outputs["Distance"], add.inputs[2])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.3
    bm.inputs["Distance"].default_value = 0.01
    nt.links.new(add.outputs[0], bm.inputs["Height"])
    nt.links.new(bm.outputs[0], b.inputs["Normal"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.78, 0.7, 0.58, 1)
    cr.color_ramp.elements[1].color = col
    nt.links.new(n.outputs["Fac"], cr.inputs[0])
    nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    return _fade(m, nt, b.outputs[0], _out(nt))


def mat_frost_glass(name, tint, rim_col, rim=1.0):
    """luminous see-through shell: a clean Fresnel edge (no refraction noise) over a faint veil,
    added over what lies inside — skin and skull in the 'see-through' shots"""
    m, nt, b = nodes_mat(name)
    out = _out(nt)
    nt.nodes.remove(b)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    k = nt.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY_ADD"
    k.inputs[1].default_value = rim
    k.inputs[2].default_value = 0.04  # faint veil everywhere
    k.name = "rim"
    nt.links.new(pw.outputs[0], k.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rim_col
    nt.links.new(k.outputs[0], em.inputs["Strength"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tint
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    return _fade(m, nt, add.outputs[0], out)


def mat_skin():
    """porcelain-skin sculpture: warm, deep subsurface, satin sheen (a neutral sculpt, not a portrait)"""
    m, nt, b = nodes_mat("skin")
    b.inputs["Base Color"].default_value = (0.86, 0.68, 0.58, 1)
    b.inputs["Subsurface Weight"].default_value = 1.0
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.6
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Sheen Weight"].default_value = 0.4
    b.inputs["Coat Weight"].default_value = 0.15
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 80.0
    n.inputs["Detail"].default_value = 8.0
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.08
    nt.links.new(n.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs[0], b.inputs["Normal"])
    return _fade(m, nt, b.outputs[0], _out(nt))


def mat_sheet():
    m, nt, b = nodes_mat("sheet")
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Col"
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Subsurface Weight"].default_value = 0.05
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 260.0
    n.inputs["Detail"].default_value = 6.0
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.1
    bm.inputs["Distance"].default_value = 0.002
    nt.links.new(n.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs[0], b.inputs["Normal"])
    return m


def mat_vapour():
    m = bpy.data.materials.new("vapour")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    vs = nt.nodes.new("ShaderNodeVolumePrincipled")
    vs.name = "vol"
    vs.inputs["Color"].default_value = (0.85, 0.93, 1.0, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 5.0, 5.0)
    nt.links.new(tc.outputs["Object"], mp.inputs[0])
    nt.links.new(mp.outputs[0], gr.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    nt.links.new(gr.outputs[1], m1.inputs[0])
    nt.links.new(nz.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    m2.name = "dens"
    m2.inputs[1].default_value = 2.0
    nt.links.new(m1.outputs[0], m2.inputs[0])
    nt.links.new(m2.outputs[0], vs.inputs["Density"])
    nt.links.new(vs.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    return m


def mat_mirror_glass():
    m, nt, b = nodes_mat("mirrorGlass")
    b.inputs["Base Color"].default_value = (0.95, 0.96, 0.98, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.02
    return m


M_GUM, M_CORT, M_SKULL = mat_gum6(), mat_cortical(), mat_cortical("skullBone", (0.92, 0.86, 0.74, 1))


def mat_enamel_veil():
    m = mat_enamel("enamelVeil", 0.4)
    nt = m.node_tree
    out = _out(nt)
    src = out.inputs[0].links[0].from_socket
    nt.links.remove(out.inputs[0].links[0])
    _fade(m, nt, src, out)
    m.node_tree.nodes["fade"].inputs[0].default_value = 0.34
    return m


M_VEIL = mat_enamel_veil()
M_SKIN = mat_skin()
M_SKIN_GLASS = mat_frost_glass("skinGlass", (1.0, 0.97, 0.95, 1), (1.0, 0.8, 0.6, 1), 1.1)
M_SKULL_GLASS = mat_frost_glass("skullGlass", (0.985, 0.985, 1.0, 1), (0.8, 0.9, 1.0, 1), 0.35)
M_SHEET = mat_sheet()
M_VAP = mat_vapour()
M_MGLASS = mat_mirror_glass()
M_GPSEC = mat_rubber("gpSec", (0.88, 0.42, 0.2, 1), 0.5)
M_PULP_INF = mat_dyed_pulp("pulpInf", (0.5, 0.03, 0.05, 1))


def fade(m, v):
    m.node_tree.nodes["fade"].inputs[0].default_value = max(0.0, min(1.0, v))


def build_extras():
    U = 1 / 11.0
    # mouth mirror: Ø 22 mm front-surface mirror in a steel rim on an angled neck and a knurled handle
    parts = []
    disc = _lathe("mmDisc", np.linspace(0, 1.6, 6) * U, lambda z, a: 11.0 * U if 0.3 * U < z < 1.3 * U else 10.6 * U, M_STEEL, 72)
    face = _lathe("mmFace", np.linspace(-0.05, 0.0, 2) * U, lambda z, a: 10.4 * U, M_MGLASS, 72)
    neck = _lathe("mmNeck", np.linspace(0, 22, 40) * U, lambda z, a: (1.5 - 0.4 * z / U / 22) * U, M_STEEL, 24)
    neck.location = (0, 0, 1.6 * U)
    neck.rotation_euler = (math.radians(-25), 0, 0)
    handle = _lathe("mmHandle", np.linspace(0, 95, 120) * U, lambda z, a: (2.9 + 0.12 * (0.5 + 0.5 * math.cos(24 * a)) * (1 if 10 < z / U < 80 else 0)) * U, M_STEEL, 48)
    handle.location = (0, -9.0 * U, 21.5 * U)
    handle.rotation_euler = (math.radians(-25), 0, 0)
    for o in (disc, face, neck, handle):
        parts.append(o)
    root = bpy.data.objects.new("mmRoot", None)
    scene.collection.objects.link(root)
    for o in parts:
        o.parent = root
        o.hide_render = True
    INSTR["mmirror"] = parts
    INSTR["mmirrorRoot"] = root
    # refrigerant vapour around the pellet (a few soft volumes)
    vap = []
    rng = np.random.default_rng(4)
    for i in range(7):
        me = bpy.data.meshes.new(f"vap{i}")
        import bmesh

        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=(2.2 + 1.8 * rng.random()) * U)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M_VAP)
        o = bpy.data.objects.new(f"vap{i}", me)
        scene.collection.objects.link(o)
        o.parent = INSTR["pliersRoot"]
        o.location = (rng.normal() * 2.5 * U, rng.normal() * 2.5 * U, (-2.2 - 3.0 * rng.random()) * U)
        o.hide_render = True
        vap.append(o)
    INSTR["vapour"] = vap


build_extras()


def place_mm(st):
    vis = st is not None
    for o in INSTR["mmirror"]:
        o.hide_render = not vis
    if vis:
        root = INSTR["mmirrorRoot"]
        root.location = Vector(to_b(st["tip"]))
        d = Vector(to_b(st["dir"])).normalized()  # mirror face normal
        root.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ------------------------------------------------------------------ the arch + context
A = json.load(open(os.path.join(MESH, "anchors.json")))
ARCH = sorted(int(f[6:-4]) for f in os.listdir(MESH) if f.startswith("tooth_"))
SKIP = set(A.get("sec_skip", []))


def rig(scale):
    """scale the studio rig for large subjects (skull / head): positions × s, power × s²"""
    for o, base, p in ((KEY, (-6, -7, 9), 2600), (RIM, (5, 8, 5), 2200), (FILL, (2, -6, -4), 450)):
        o.location = (base[0] * scale, base[1] * scale, base[2] * scale)
        o.data.energy = p * scale * scale
        o.data.size, o.data.size_y = (6 * scale, 4 * scale) if o is KEY else (5 * scale, 3 * scale) if o is RIM else (6 * scale, 6 * scale)


def apply_state(st):
    LIB.clear()
    rig(st.get("light", 1.0))
    xr = st.get("xray", 0) > 0.5
    side = st.get("side", "left")
    low = (0.0, 0.0, -st.get("open", 0.0))
    secU, secL = st.get("secU", 0) > 0.5, st.get("secL", 0) > 0.5
    gum, bone = st.get("gum", 0.0), st.get("bone", 0.0)
    g26, g36 = st.get("ghost26", 0) > 0.5, st.get("ghost36", 0) > 0.5
    for f in ARCH + [26, 36]:
        up = f // 10 in (1, 2)
        if side == "left" and f // 10 in (1, 4):
            continue
        sec = secU if up else secL
        loc = (0, 0, 0) if up else low
        hero = f in (26, 36)
        name = f"hero{f}" if hero else f"tooth_{f}"
        if sec and not xr:
            if f in SKIP:
                continue
            if LIB.has(f"sec_tooth_{f}"):
                name = f"sec_tooth_{f}"
        mat = M_XR if xr else (M_VEIL if (f == 26 and g26) else M_GHOST if (f == 36 and g36) else M_EN)
        LIB.place(f"t{f}", name, mat, loc)
    if xr:  # radiograph: the pulp space radiolucent (holdout), the root filling radiopaque, bone faint
        LIB.place("p26", "pulp26", M_HOLD)
        LIB.place("gp", "gp36", M_XRGP, low)
        for part in ("u", "l"):
            LIB.place(f"bx{part}", f"bone_{part}", M_XRB, (0, 0, 0) if part == "u" else low)
    else:
        if secU:
            LIB.place("p26", "sec_pulp26", M_PULP_INF)
            pulp_emission_m(M_PULP_INF, st.get("pulpGlow", 0.0) * 1.2)
            LIB.place("shu", "sec_sheet_u", M_SHEET)
        elif g26:
            LIB.place("p26", "pulp26", M_PULP)
            pulp_emission(st.get("pulpGlow", 0.0) * 6.0)
        if secL:
            LIB.place("gp", "sec_gp36", M_GPSEC, low)
            LIB.place("shl", "sec_sheet_l", M_SHEET, low)
        elif g36 and st.get("gp", 0) > 0.5:
            LIB.place("gp", "gp36", M_GP, low)
        for part, sec in (("u", secU), ("l", secL)):
            loc = (0, 0, 0) if part == "u" else low
            if gum > 0.01:
                LIB.place(f"g{part}", (f"sec_gum_{part}" if sec else f"gum_{part}"), M_GUM, loc)
            if bone > 0.01 or sec:
                LIB.place(f"b{part}", (f"sec_bone_{part}" if sec else f"bone_{part}"), M_CORT, loc)
        fade(M_GUM, gum)
        fade(M_CORT, 1.0)
    sk = st.get("skull", 0.0)
    if sk > 0.01:
        glass = st.get("skullGlass", 0) > 0.5
        LIB.place("skull", "skull", M_SKULL)
        fade(M_SKULL, sk * (0.11 if glass else 1.0))
    hd, hg = st.get("head", 0.0), st.get("headGlass", 0.0)
    if hd > 0.01:
        LIB.place("head", "head", M_SKIN)
        fade(M_SKIN, hd)
    if hg > 0.01:
        LIB.place("headG", "head", M_SKIN_GLASS, separate=True)
        fade(M_SKIN_GLASS, hg)
    gd = st.get("gold26", 0.0)
    if gd > 0.01:
        LIB.place("g26", "shell_26", M_GOLD, separate=True)
        set_glow(M_GOLD, 2.0 * gd)
    nv = st.get("nerves", 0.0)
    if nv > 0.01:
        for key, m in (("v2", M_V2), ("v3", M_V3), ("root", M_ROOT)):
            LIB.place(f"n{key}", f"nerve_{key}", m, low if key == "v3" else (0, 0, 0))
            s = st.get("sig_" + key, [-1, 0])
            nerve_set(m, nv, s[0], 9.0 * s[1], 0.55 * nv, 0.05)
        set_glow(M_GANG, 0.4 + st.get("gang", 0.0) * 1.6)
        set_glow(M_NUC, 0.3 + st.get("brain", 0.0) * 1.7)
        LIB.place("gang", "ganglion", M_GANG)
        LIB.place("nuc", "nucleus", M_NUC)
    place_instr("mirror", st.get("mirror"))
    place_instr("pliers", st.get("pliers"))
    fr = (st.get("pliers") or {}).get("frost", 0.0) if st.get("pliers") else 0.0
    for i, o in enumerate(INSTR["vapour"]):
        o.hide_render = fr < 0.05
    M_VAP.node_tree.nodes["dens"].inputs[1].default_value = 6.0 * fr
    place_mm(st.get("mmirror"))
    aim_camera(cam, st["cam"])


shots = json.load(open(SHOTS))
lo, hi = 0, None
if FRAMES:
    a, b = FRAMES.split(":")
    lo, hi = int(a), int(b)
# Identical consecutive states (holds) are rendered once and copied: the scene is a pure function of the
# state and Cycles' seed is fixed, so the copy is the frame Blender would have produced. A hold that starts
# before this chunk is rendered once here too (plan_chunks.py keeps holds inside one chunk anyway).
import shutil  # noqa: E402

os.makedirs(OUT, exist_ok=True)
hi = len(shots) if hi is None else min(hi, len(shots))
prev_key, prev_fn, copied = None, None, 0
for i in range(lo, hi):
    st = shots[i]
    if st is None:
        prev_key = None
        continue
    fn = os.path.join(OUT, st.get("name", f"f{i:04d}") + ".png")
    key = json.dumps({k: v for k, v in st.items() if k != "name"}, sort_keys=True)
    if key == prev_key and prev_fn and os.path.exists(prev_fn):
        shutil.copyfile(prev_fn, fn)
        copied += 1
        print("copied", fn, "<-", os.path.basename(prev_fn), flush=True)
    else:
        render_shots(scene, shots, OUT, apply_state, i, i + 1, force="--force" in args)
    prev_key, prev_fn = key, fn
print(f"held frames copied: {copied}", flush=True)
