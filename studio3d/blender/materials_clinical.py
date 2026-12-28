"""
Dt Sidi Studio · 3D library · clinical / atlas materials (print and teaching plates).

  mat_cleared(name)      "cleared tooth": the classic transparent-specimen look (translucent dentin and enamel)
  mat_dyed_pulp(name)    dye-filled pulp space inside a cleared tooth
  mat_tissue(name)       opaque layered tissue from the "Col" vertex colour (cut faces: enamel/dentin/pulp)
  mat_surface(name)      natural tooth surface from "Col": RGB colour, alpha = gloss (1 enamel … 0 cut dentin)
  mat_steel(name, tint)  stainless steel / NiTi instrument metal
  mat_carbide(name)      tungsten-carbide bur head
  mat_plastic(name, c)   instrument handles (ISO colour code)
  mat_rubber(name, c)    rubber dam / silicone stops
"""
import bpy


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    return m, nt, b, out


def mat_cleared(name="cleared", tint=(0.98, 0.93, 0.82, 1), density=0.35, ior=1.15):
    """IOR ≈ 1.15: a cleared specimen sits in an index-matched medium (methyl salicylate), so it barely refracts"""
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = tint
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Coat Weight"].default_value = 0.4
    b.inputs["Coat Roughness"].default_value = 0.05
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.93, 0.78, 0.55, 1)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def mat_dyed_pulp(name="pulpDye", color=(0.62, 0.04, 0.07, 1)):
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = 0.35
    b.inputs["Subsurface Weight"].default_value = 0.4
    b.inputs["Subsurface Radius"].default_value = (0.4, 0.05, 0.05)
    b.inputs["Coat Weight"].default_value = 0.3
    return m


def mat_tissue(name="tissue", rough=0.5, sss=0.08, coat=0.15):
    m, nt, b, out = _new(name)
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Col"
    nt.links.new(c.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.45, 0.3)
    b.inputs["Subsurface Scale"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.2
    return m


def mat_steel(name="steel", tint=(0.8, 0.8, 0.82, 1), rough=0.22):
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = tint
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = 0.4
    return m


def mat_plastic(name, color, rough=0.35):
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.2
    return m


def mat_rubber(name, color, rough=0.6):
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = 0.15
    return m


def mat_surface(name="surface", sss=0.22):
    """extracted-tooth look: enamel glossy and translucent, cementum/cut dentin matte. Vertex colour 'Col':
    RGB = colour, A = gloss (drives roughness 0.55→0.2 and a thin clear coat, as moist enamel)"""
    m, nt, b, out = _new(name)
    c = nt.nodes.new("ShaderNodeVertexColor")
    c.layer_name = "Col"
    nt.links.new(c.outputs["Color"], b.inputs["Base Color"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value = 0.55
    rough.inputs["To Max"].default_value = 0.3
    nt.links.new(c.outputs["Alpha"], rough.inputs["Value"])
    nt.links.new(rough.outputs["Result"], b.inputs["Roughness"])
    coat = nt.nodes.new("ShaderNodeMath")
    coat.operation = "MULTIPLY"
    coat.inputs[1].default_value = 0.25
    nt.links.new(c.outputs["Alpha"], coat.inputs[0])
    nt.links.new(coat.outputs[0], b.inputs["Coat Weight"])
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.62, 0.38)
    b.inputs["Subsurface Scale"].default_value = 0.35
    return m


def mat_carbide(name="carbide"):
    m, nt, b, out = _new(name)
    b.inputs["Base Color"].default_value = (0.52, 0.53, 0.55, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.32
    return m


def mat_cleared_im(name="clearedIM", tint=(1.0, 0.9, 0.72, 1), density=0.12, edge=0.55):
    """index-matched cleared specimen: no refraction (the specimen sits in a medium of its own index), so the
    dyed canals keep their true position and receive light. Transparent body + amber volume absorption +
    a Fresnel-weighted gloss and a faint milky edge that draws the outline."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tint
    milk = nt.nodes.new("ShaderNodeBsdfDiffuse")
    milk.inputs["Color"].default_value = (0.96, 0.9, 0.8, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.14
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 1.6
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    sc = nt.nodes.new("ShaderNodeMath")
    sc.operation = "MULTIPLY"
    sc.inputs[1].default_value = edge
    nt.links.new(pw.outputs[0], sc.inputs[0])
    m1 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(sc.outputs[0], m1.inputs[0])
    nt.links.new(tr.outputs[0], m1.inputs[1])
    nt.links.new(milk.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], m2.inputs[0])
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(gl.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], out.inputs["Surface"])
    vol = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vol.inputs["Color"].default_value = (0.95, 0.84, 0.62, 1)
    vol.inputs["Density"].default_value = density
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m
