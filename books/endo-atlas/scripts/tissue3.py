"""ENDODONTİ KLİNİK ATLASI · v3 · tissue model and materials of the micro-CT 26 (prep_mel26.py output).

The micro-CT surface gives the outer tooth and the pulp space exactly. Enamel and cementum are not separated in the
published surface, so their layers are modelled from mean values (documented in the captions):
  enamel  0 at the CEJ → ≈1.3 mm on the axial walls (2.2 mm above the CEJ) → ≈2.3 mm at the cusp tips;
          the dentino-enamel junction is the offset of a smoothed outer surface (it does not follow the fissures)
  CEJ     ≈0.9 mm below the cervical contour level on the buccal/palatal faces, curving ≈0.9 mm occlusally on the
          proximal faces (measured: MD 10.3 / BL 11.6 mm at the height of contour; cervical MD 8.2 mm)
  cementum 0.05 mm at the CEJ → 0.25 mm at the apex (acellular cervically, cellular apically)
Colours are those of freshly extracted, sectioned teeth (moist): translucent blue-grey-white enamel over yellow
dentin, ochre-yellow dentin on the cut face (lighter toward the pulp), duller brown-yellow cementum, red pulp.

Vertex colour "Col": RGB + A = tissue code (0 root surface, .25 cut cementum, .5 cut dentin, .75 cut enamel,
1 enamel surface). mat_tooth3 maps the code to roughness / translucency / wet coat / micro-relief.
"""
import json
import os

import bpy
import numpy as np
from scipy import ndimage as nd

from voxel import sample  # studio3d/blender (on sys.path via atlas_scene)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Tooth26:
    def __init__(self, directory):
        d = np.load(os.path.join(directory, "u26.npz"))
        sd = np.load(os.path.join(directory, "u26_sdf.npz"))
        self.lm = json.load(open(os.path.join(directory, "u26.json")))
        self.o, self.st = d["origin"], float(d["step"])
        self.tooth, self.pulp = d["tooth"], d["pulp"]
        # drop pulp-space fragments < 0.01 mm³ (apical voxels at the resolution limit render as debris)
        lab, n = nd.label(self.pulp)
        sz = np.bincount(lab.ravel())
        keep = sz * float(d["step"]) ** 3 >= 0.01
        keep[0] = False
        self.pulp = keep[lab]
        Sp = sd["pulp"].copy()
        Sp[nd.binary_dilation(d["pulp"] & ~self.pulp, iterations=2)] = 0.1
        self.St, self.Sp = sd["tooth"], nd.gaussian_filter(Sp, 1.0)  # σ 1 voxel: no voxel steps on the pulp outline
        self.shape = self.St.shape
        self.xs, self.ys, self.zs = [self.o[k] + self.st * np.arange(self.shape[k]) for k in range(3)]
        self.Ss = nd.gaussian_filter(self.St, 0.6 / self.st)  # smoothed outer surface (for the DEJ)
        self.top = float(self.zs[np.nonzero(self.tooth.any((0, 1)))[0].max()])
        self.rx = 4.6  # half the cervical MD width (mm)
        self.MS = self.lm["mesial_sign"]
        self.AP = {k: np.array(v) for k, v in self.lm["apex"].items()}
        self.ORI = {k: np.array(v) for k, v in self.lm["orifice"].items()}
        ip = np.argwhere(self.pulp & (self.zs[None, None, :] > -1.0))
        self.chamber_c = self.o + ip.mean(0) * self.st if len(ip) else np.zeros(3)
        self.MID = {k: np.array(v) for k, v in self.lm["canal_mid"].items()}

    # ------------------------------------------------------------------ layers (point queries)
    def cej(self, x):
        return -0.9 + 0.9 * np.clip((x / self.rx) ** 2, 0, 1)

    def enamel_thick(self, p):
        h = p[:, 2] - self.cej(p[:, 0])
        return 1.3 * smoothstep(0, 2.2, h) + 1.0 * smoothstep(self.top - 3.2, self.top - 0.4, p[:, 2])

    def enamel_depth(self, p):
        """>0 inside the enamel layer (mm from the DEJ)"""
        ss = sample(self.Ss, self.o, self.st, p)
        h = p[:, 2] - self.cej(p[:, 0])
        return np.where(h > 0, self.enamel_thick(p) + ss, -1.0)

    def cem_thick(self, p):
        return 0.05 + 0.2 * np.clip((self.cej(p[:, 0]) - p[:, 2]) / 12.0, 0, 1) ** 1.3

    def enamel_sdf(self):
        """SDF (approx.) of the enamel cap: inside the tooth, outside the DEJ, above the CEJ"""
        X, Y, Z = np.meshgrid(self.xs, self.ys, self.zs, indexing="ij", sparse=True)
        h = Z - self.cej(X)
        thick = 1.3 * smoothstep(0, 2.2, h) + 1.0 * smoothstep(self.top - 3.2, self.top - 0.4, Z)
        return np.maximum(np.maximum(self.St, -(self.Ss + thick)), -h).astype(np.float32)

    def colour(self, p, cut=None, seed=3):
        """per-vertex RGBA (A = tissue code). cut: signed distance function of the cut plane(s) (|d|<0.03 = cut face)"""
        rng = np.random.default_rng(seed)
        n = len(p)
        st = sample(self.St, self.o, self.st, p)
        sp = sample(self.Sp, self.o, self.st, p)
        ed = self.enamel_depth(p)
        thick = self.enamel_thick(p)
        h = p[:, 2] - self.cej(p[:, 0])
        on_cut = np.zeros(n, bool) if cut is None else np.abs(cut(p)) < 0.035
        # mottling (low-frequency) and grain (per vertex)
        mott = 1 + 0.035 * np.sin(p[:, 0] * 2.1 + np.sin(p[:, 2] * 1.3)) * np.cos(p[:, 1] * 1.7 + p[:, 2] * 0.9)
        grain = 1 + rng.normal(0, 0.012, n)
        col = np.zeros((n, 3))
        code = np.zeros(n)
        # --- outer surfaces (moist extracted tooth)
        enamel_white = np.array([0.92, 0.90, 0.83])
        dentin_show = np.array([0.84, 0.66, 0.40])  # thin cervical enamel lets the yellow dentin show through
        cusp_grey = np.array([0.86, 0.87, 0.85])  # thick translucent enamel at the cusps: blue-grey
        w = smoothstep(0.15, 1.4, thick)[:, None]
        e_out = dentin_show * (1 - w) + enamel_white * w
        wc = 0.35 * smoothstep(1.6, 2.3, thick)[:, None]
        e_out = e_out * (1 - wc) + cusp_grey * wc
        apical = np.clip(-h / 12, 0, 1)[:, None]
        cem_out = np.array([0.76, 0.58, 0.36]) * (1 - apical) + np.array([0.62, 0.45, 0.28]) * apical
        surf_en = h > 0
        col[:] = np.where(surf_en[:, None], e_out, cem_out)
        code[:] = np.where(surf_en, 1.0, 0.0)
        # --- cut faces
        if on_cut.any():
            depth = -st
            # dentin: ochre-yellow; lighter/yellower circumpulpal dentin, slightly deeper tone toward the DEJ
            dent = np.array([0.93, 0.70, 0.38]) + np.array([0.06, 0.06, 0.02]) * smoothstep(0.8, 0.0, sp)[:, None] \
                - np.array([0.03, 0.04, 0.04]) * smoothstep(0.8, 0.0, -ed)[:, None]
            # dentinal tubules: fine streaks radiating from the pulp in the crown, ⟂ the canal in the root
            c0 = self.chamber_c
            ang = np.arctan2(p[:, 2] - c0[2], (p[:, :2] - c0[:2]) @ self.cut_u if hasattr(self, "cut_u") else p[:, 0] - c0[0])
            crown = smoothstep(-1.5, 0.5, p[:, 2])
            streak = crown * np.sin(ang * 260) + (1 - crown) * np.sin(p[:, 2] * 38 + 0.4 * np.sin(p[:, 0] * 3))
            dent = dent * (1 + 0.008 * streak)[:, None]  # tubules: barely visible at macro scale
            # enamel on the cut: translucent blue-grey, brighter at the surface, greyer toward the DEJ (prisms run
            # outward; Hunter-Schreger banding faintly in the inner two thirds)
            frac = np.clip(ed / np.maximum(thick, 1e-3), 0, 1)
            c_en = np.array([0.62, 0.67, 0.71]) * (1 - frac[:, None]) + np.array([0.80, 0.83, 0.83]) * frac[:, None]
            hsb = (frac < 0.66) * np.sin(ang * 90 + 6 * frac)
            c_en = c_en * (1 + 0.015 * hsb)[:, None]
            c_cem = np.array([0.62, 0.46, 0.28])
            is_en = on_cut & (ed > 0)
            is_cem = on_cut & ~is_en & (depth < self.cem_thick(p)) & (h < 0.2)
            is_den = on_cut & ~is_en & ~is_cem
            col[is_den], code[is_den] = dent[is_den], 0.5
            col[is_en], code[is_en] = c_en[is_en], 0.75
            col[is_cem], code[is_cem] = c_cem, 0.25
        col = col * (mott * grain)[:, None]
        return np.concatenate([np.clip(col, 0, 1), code[:, None]], 1)


# ---------------------------------------------------------------------- materials
def _mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])
    return m, nt, b


def _ramp(nt, src, stops, interp="LINEAR"):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = interp
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], (stops[0][1],) * 3 + (1,)
    el[1].position, el[1].color = stops[-1][0], (stops[-1][1],) * 3 + (1,)
    for pos, v in stops[1:-1]:
        e = el.new(pos)
        e.color = (v,) * 3 + (1,)
    nt.links.new(src, r.inputs[0])
    return r.outputs[0]


def mat_tooth3(name="tooth3"):
    m, nt, b = _mat(name)
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    nt.links.new(vc.outputs["Color"], b.inputs["Base Color"])
    a = vc.outputs["Alpha"]
    #            code:  0 root   .25 cut cem  .5 cut dentin  .75 cut enamel  1 enamel surface
    # a flat cut face mirrors the studio: keep its specular low so the tissue colour reads (moist, not glazed)
    nt.links.new(_ramp(nt, a, [(0, 0.62), (0.25, 0.55), (0.5, 0.48), (0.75, 0.30), (1, 0.24)]), b.inputs["Roughness"])
    nt.links.new(_ramp(nt, a, [(0, 0.06), (0.25, 0.05), (0.5, 0.08), (0.75, 0.30), (1, 0.35)]), b.inputs["Subsurface Weight"])
    nt.links.new(_ramp(nt, a, [(0, 0.02), (0.25, 0.02), (0.5, 0.04), (0.75, 0.10), (1, 0.30)]), b.inputs["Coat Weight"])
    nt.links.new(_ramp(nt, a, [(0, 0.35), (0.25, 0.25), (0.5, 0.25), (0.75, 0.45), (1, 0.6)]), b.inputs["Specular IOR Level"])
    b.inputs["Subsurface Radius"].default_value = (0.9, 0.62, 0.40)  # warm scatter (dentin shows through)
    b.inputs["Subsurface Scale"].default_value = 0.45
    b.inputs["IOR"].default_value = 1.62  # enamel / hydroxyapatite
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Coat IOR"].default_value = 1.33  # moist surface
    # micro-relief: fine noise everywhere; perikymata (≈0.1 mm horizontal ridges) on the enamel surface only
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14.0
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = 1.6  # Blender wave scale: ≈ bands per 2π mm·scale → ~0.6 mm visual rhythm
    wv.inputs["Distortion"].default_value = 3.0
    wv.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    en = nt.nodes.new("ShaderNodeMath")
    en.operation = "GREATER_THAN"
    en.inputs[1].default_value = 0.9
    nt.links.new(a, en.inputs[0])
    pk = nt.nodes.new("ShaderNodeMath")
    pk.operation = "MULTIPLY"
    nt.links.new(wv.outputs["Fac"], pk.inputs[0])
    nt.links.new(en.outputs[0], pk.inputs[1])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.35
    nt.links.new(pk.outputs[0], mix.inputs[0])
    nt.links.new(nz.outputs["Fac"], mix.inputs[2])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.01
    nt.links.new(mix.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def mat_pulp3(name="pulp3"):
    """vital pulp: wet, red, translucent soft tissue with darker vessel streaks along the canal"""
    m, nt, b = _mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.2, 2.2, 0.35)  # streaks run along the long axis
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.5
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.40, (0.30, 0.01, 0.03, 1)  # vessel
    e[1].position, e[1].color = 0.60, (0.70, 0.07, 0.07, 1)  # pulp tissue
    nt.links.new(nz.outputs["Fac"], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.15, 0.1)
    b.inputs["Subsurface Scale"].default_value = 0.35
    b.inputs["Coat Weight"].default_value = 0.3
    b.inputs["Coat Roughness"].default_value = 0.1
    b.inputs["Coat IOR"].default_value = 1.33
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def mat_metal3(name="steel3", kind="steel"):
    """instrument metal. steel: bright stainless, brushed along the instrument axis (Z of the object);
    niti: nickel-titanium, slightly darker and warmer, finer satin finish; carbide: grey sintered carbide"""
    base, rough, aniso = {"steel": ((0.80, 0.80, 0.82), 0.27, 0.65),
                          "niti": ((0.66, 0.64, 0.61), 0.33, 0.45),
                          "carbide": ((0.50, 0.51, 0.53), 0.30, 0.0),
                          "gold": ((0.96, 0.78, 0.45), 0.2, 0.3)}[kind]
    m, nt, b = _mat(name)
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    b.inputs["Anisotropic"].default_value = aniso
    tg = nt.nodes.new("ShaderNodeTangent")
    tg.direction_type = "RADIAL"
    tg.axis = "Z"
    nt.links.new(tg.outputs[0], b.inputs["Tangent"])
    # fine machining marks
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (60, 60, 1.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = rough * 0.75
    rr.inputs["To Max"].default_value = rough * 1.35
    nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def studio_world(sc, strength=0.6):
    """dark studio with two long soft boxes and a floor bounce: gives metal and wet tissue readable reflections
    while the film stays transparent (the page supplies the plate)"""
    w = sc.world
    nt = w.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    # vertical gradient (dark floor → grey top)
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.02, 0.02, 0.025, 1)
    e[1].position, e[1].color = 1.0, (0.08, 0.085, 0.09, 1)
    nt.links.new(sep.outputs["Z"], r.inputs[0])
    # soft boxes: bands in the azimuth
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "RADIAL"
    nt.links.new(tc.outputs["Generated"], gr.inputs[0])
    rb = nt.nodes.new("ShaderNodeValToRGB")
    rb.color_ramp.interpolation = "EASE"
    e = rb.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1)
    e[1].position, e[1].color = 1.0, (0, 0, 0, 1)
    for pos, v in ((0.10, 0), (0.14, 3.0), (0.20, 3.0), (0.24, 0), (0.60, 0), (0.64, 1.6), (0.72, 1.6), (0.76, 0)):
        x = e.new(pos)
        x.color = (v, v, v * 1.02, 1)
    nt.links.new(gr.outputs["Fac"], rb.inputs[0])
    add = nt.nodes.new("ShaderNodeMix")
    add.data_type = "RGBA"
    add.blend_type = "ADD"
    add.inputs["Factor"].default_value = 1.0
    nt.links.new(r.outputs[0], add.inputs[6])
    nt.links.new(rb.outputs[0], add.inputs[7])
    nt.links.new(add.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = strength
    return bg


def mat_removed(name="removed", color=(0.15, 0.85, 1.0), core=0.22, strength=1.6):
    """the tissue removed in this step: thin cyan glass with a brighter rim (Fresnel), so the shape reads"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n_ in list(nt.nodes):
        nt.nodes.remove(n_)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = core
    rr.inputs["To Max"].default_value = 0.85
    nt.links.new(lw.outputs["Facing"], rr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rr.outputs["Result"], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m
