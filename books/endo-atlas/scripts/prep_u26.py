"""
Endodontic Atlas · prepare the Dundee maxillary first molar (u26_mb2.glb, CC BY 4.0) as a voxel model.

Frame (mm): +Z occlusal → apical is -Z, origin at the centre of the cervical (CEJ) level,
+X mesial, -Y buccal (camera at -Y sees the buccal face), +Y palatal. The model is a LEFT molar (26);
the frame is anatomical, so it is not mirrored.
Scale: the model is scaled to a 20.5 mm crown-to-apex length (textbook mean for the maxillary first molar).

Writes <out>/u26.npz: tooth (outer solid), pulp (pulp space), enamel-surface mask, landmarks.
Usage: python prep_u26.py <glb> <out> [--step 0.06]
"""
import json
import sys

import bpy  # noqa: I001
import numpy as np
from scipy import ndimage as nd

import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "studio3d", "blender"))
from voxel import majority_voxelize, mesh_arrays, voxelize  # noqa: E402

args = sys.argv[1:]
GLB, OUT = args[0], args[1]
STEP = float(args[args.index("--step") + 1]) if "--step" in args else 0.06
LENGTH = 20.5

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
tooth_o = bpy.data.objects["Object_4"]
pulp_o = [bpy.data.objects["Object_7"]]

# vertex colour → enamel (white crown) vs root (yellow) per vertex
me = tooth_o.data
ca = me.color_attributes["Color"]
cc = np.array([d.color[:] for d in ca.data])
loops_v = np.array([l.vertex_index for l in me.loops])
vcol = np.zeros((len(me.vertices), 4))
cnt = np.zeros(len(me.vertices))
np.add.at(vcol, loops_v, cc)
np.add.at(cnt, loops_v, 1)
vcol /= np.maximum(cnt, 1)[:, None]
V0 = np.array([(tooth_o.matrix_world @ v.co)[:] for v in me.vertices])
white = vcol[:, 2] / np.maximum(vcol[:, 0], 1e-6)  # enamel ≈ 0.95, root ≈ 0.55

PT, FT = mesh_arrays([tooth_o])
PP, FP = mesh_arrays(pulp_o)

# ---- frame
c0 = PT.mean(0)
w, ev = np.linalg.eigh(np.cov((PT - c0).T))
ax = ev[:, 2]
h = (V0 - c0) @ ax
if white[h > np.percentile(h, 80)].mean() < white[h < np.percentile(h, 20)].mean():
    ax = -ax  # the whiter (enamel) end is the crown: make it +ax
hT = (PT - c0) @ ax
s = LENGTH / (hT.max() - hT.min())
# apices: pulp vertices nearest the root end, clustered
hp = (PP - c0) @ ax
tip = PP[hp < hp.min() + 0.12 * (hp.max() - hp.min())]
# greedy clustering of tip points (distance 0.08 model units)
cl = []
for p in tip:
    for c in cl:
        if np.linalg.norm(c["p"] - p) < 0.12:
            c["pts"].append(p)
            c["p"] = np.mean(c["pts"], 0)
            break
    else:
        cl.append({"p": p.copy(), "pts": [p]})
# keep the 4 apical-most clusters
for c in cl:
    c["h"] = (c["p"] - c0) @ ax
cl = sorted(cl, key=lambda c: c["h"])[:4]
A = np.array([c["p"] for c in cl])
# palatal = the apex farthest (horizontally) from the others; MB1/MB2 = the closest pair
def horiz(v):
    return v - (v @ ax)[..., None] * ax
D = np.linalg.norm(horiz(A[:, None] - A[None]), axis=2)
pal = int(np.argmax(D.sum(1)))
rest = [i for i in range(len(A)) if i != pal]
pairs = sorted(((D[i, j], i, j) for i in rest for j in rest if i < j))
mb_a, mb_b = pairs[0][1], pairs[0][2]
db = [i for i in rest if i not in (mb_a, mb_b)][0]
mb_mid = (A[mb_a] + A[mb_b]) / 2
buccal_mid = (mb_mid + A[db]) / 2
ypal = horiz(A[pal] - buccal_mid)
ypal /= np.linalg.norm(ypal)
xmes = horiz(mb_mid - A[db])
xmes -= ypal * (xmes @ ypal)
xmes /= np.linalg.norm(xmes)
z = ax
# right-handed check: x × y should be z for (mesial, palatal, occlusal) of a LEFT maxillary tooth
R = np.stack([xmes, ypal, z])
MESIAL_SIGN = 1
if np.linalg.det(R) < 0:  # keep a proper rotation (never mirror the real tooth): +X becomes distal
    R[0] = -R[0]
    MESIAL_SIGN = -1


# CEJ level: mean height of the enamel/root boundary vertices
hv = (V0 - c0) @ ax
cej_h = 0.0
_cz = (((V0[white > 0.78] - c0) @ R.T)[:, 2])
cej_h = np.percentile(_cz, 2)  # lowest enamel (white) surface = the cervical line


def tf(P):
    Q = (P - c0) @ R.T
    Q[:, 2] -= cej_h
    return Q * s


T, Pp = tf(PT), tf(PP)
lo = np.minimum(T.min(0), Pp.min(0)) - 0.5
hi = np.maximum(T.max(0), Pp.max(0)) + 0.5
shape = np.ceil((hi - lo) / STEP).astype(int) + 1
print("grid", shape, "voxels", int(np.prod(shape)), flush=True)
tooth = voxelize(T, FT, lo, STEP, shape)
# pulp: majority vote in its own bounding box (the mesh has small holes)
plo = Pp.min(0) - 0.2
phi = Pp.max(0) + 0.2
i0 = np.floor((plo - lo) / STEP).astype(int)
i1 = np.ceil((phi - lo) / STEP).astype(int)
sub = majority_voxelize(Pp, FP, lo + i0 * STEP, STEP, i1 - i0)
pulp = np.zeros(shape, bool)
pulp[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = sub
pulp = nd.binary_closing(pulp, iterations=1) & tooth
# enamel: outer layer of the crown, from the model's own colour map (white surface above the CEJ)
Vw = tf(V0)
crown_pts = Vw[white > 0.78]
lm = {
    "apex": {k: (tf(A[i:i + 1])[0]).tolist() for k, i in (("P", pal), ("MB_a", mb_a), ("MB_b", mb_b), ("DB", db))},
    "length": LENGTH,
    "mesial_sign": MESIAL_SIGN,
    "scale": s,
    "step": STEP,
    "origin": lo.tolist(),
}
np.savez_compressed(OUT + "/u26.npz", tooth=tooth, pulp=pulp, crown_pts=crown_pts.astype(np.float32),
                    origin=lo, step=STEP, T=T.astype(np.float32), FT=FT, Pp=Pp.astype(np.float32), FP=FP)
json.dump(lm, open(OUT + "/u26.json", "w"), indent=1)
print("tooth vox", int(tooth.sum()), "pulp vox", int(pulp.sum()), "pulp vol mm3", round(pulp.sum() * STEP ** 3, 1), flush=True)
print(json.dumps(lm["apex"]))

# signed distance fields (sub-voxel surfaces for the clinical sequences)
from voxel import sdf_from_mesh  # noqa: E402

sdf_t = sdf_from_mesh(T, FT, lo, STEP, tooth)
sdf_p = sdf_from_mesh(Pp, FP, lo, STEP, pulp)
np.savez_compressed(OUT + "/u26_sdf.npz", tooth=sdf_t, pulp=sdf_p)
print("sdf written", flush=True)
