"""
Dt Sidi Studio · 3D library · approved Cycles materials (the permanent standard since Ep05).

Every material is a node tree built from code, so a new episode imports it instead of rebuilding it:
  enamel (subsurface, wet clear-coat, vertex-colour layers), gum (stippled mucosa, sparse vessels,
  subsurface), bone (trabecular shader), section (flat-lit vertex-coloured cut faces), plaque,
  sealant (glossy resin) and glow (fresnel rim for highlighting a structure).

Usage:
    import sys; sys.path.insert(0, "<repo>/studio3d/blender")
    from materials import mat_enamel, mat_gum, ...
"""
import bpy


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
