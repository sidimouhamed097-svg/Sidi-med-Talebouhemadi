"""
Dt Sidi Studio · 3D library · clinical / atlas materials (print and teaching plates).

  mat_cleared(name)      "cleared tooth": the classic transparent-specimen look (translucent dentin and enamel)
  mat_dyed_pulp(name)    dye-filled pulp space inside a cleared tooth
  mat_tissue(name)       opaque layered tissue from the "Col" vertex colour (cut faces: enamel/dentin/pulp)
  mat_steel(name, tint)  stainless steel / NiTi instrument metal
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
