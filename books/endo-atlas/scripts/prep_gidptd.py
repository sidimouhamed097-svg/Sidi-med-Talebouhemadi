"""
Endodontic Atlas · prepare the GIDPTD mandibular molar (Universitat de València, CC BY 4.0) as SDF volumes.

The model is one closed surface: the outer tooth joined, through an opened access cavity, to the inner
surface of the whole pulp space. So the inside of the mesh is the dentin. The canal space is recovered as
the thin tunnels a morphological closing fills.

Frame (mm): +Z occlusal, the root end at the bottom, CEJ ≈ z 0; +X mesial (the root with two canals);
-Y buccal (decided from the two mesial canals: MB is the more buccal one, by convention -Y).
Writes <out>/l36.npz: dentin SDF, canal mask, canal centre lines (MB, ML, D) from orifice to apex.
Usage: python prep_gidptd.py <glb> <out> [--step 0.05]
"""
import json
import os
import sys

import bpy  # noqa: I001
import numpy as np
from scipy import ndimage as nd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "studio3d", "blender"))
from voxel import mesh_arrays, sdf_from_mesh, voxelize  # noqa: E402

args = sys.argv[1:]
GLB, OUT = args[0], args[1]
STEP = float(args[args.index("--step") + 1]) if "--step" in args else 0.05
LENGTH = 21.0  # mean crown-to-apex length of the mandibular first molar (mm)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
P0, F = mesh_arrays([o for o in bpy.data.objects if o.type == "MESH"])
c0 = P0.mean(0)
w, ev = np.linalg.eigh(np.cov((P0 - c0).T))
ax = ev[:, 2]
s = LENGTH / np.ptp((P0 - c0) @ ax)
P = (P0 - c0) * s

# provisional frame, voxelise, find the access opening (crown end)
def frame(P, z):
    x = np.cross(z, [1.0, 0, 0]) if abs(z[0]) < 0.9 else np.cross(z, [0, 1.0, 0])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.stack([x, y, z])


R = frame(P, ax)
Q = P @ R.T
lo, hi = Q.min(0) - 0.6, Q.max(0) + 0.6
shape = np.ceil((hi - lo) / STEP).astype(int) + 1
dentin = voxelize(Q, F, lo, STEP, shape)
zs = lo[2] + STEP * np.arange(shape[2])
# the crown end is where the cross-section is widest
area = dentin.sum((0, 1))
if area[: len(area) // 2].sum() > area[len(area) // 2:].sum():
    R = np.stack([-R[0], R[1], -R[2]])  # flip z (keep the rotation proper)
    Q = P @ R.T
    lo, hi = Q.min(0) - 0.6, Q.max(0) + 0.6
    shape = np.ceil((hi - lo) / STEP).astype(int) + 1
    dentin = voxelize(Q, F, lo, STEP, shape)
    zs = lo[2] + STEP * np.arange(shape[2])
print("grid", shape, flush=True)

# canal space: what a closing of the dentin fills (thin tunnels), plus the chamber (open to the access)
closed = nd.binary_closing(dentin, structure=nd.generate_binary_structure(3, 1), iterations=int(0.7 / STEP))
canal = closed & ~dentin
canal = nd.binary_opening(canal, iterations=1)
lab, n = nd.label(canal)
sizes = nd.sum(canal, lab, range(1, n + 1))
keep = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
canal = keep
# roots: components of the dentin cross-section at a low level → mesial root has 2 canals
zc = zs[np.nonzero(canal.any((0, 1)))[0]]
z_low = zc.min() + 0.35 * np.ptp(zc)
k = int((z_low - lo[2]) / STEP)
rl, nr = nd.label(dentin[:, :, k])
cl, nc = nd.label(canal[:, :, k])
cent = nd.center_of_mass(canal[:, :, k], cl, range(1, nc + 1))
roots = {}
for ci, cc in enumerate(cent):
    r = rl[int(cc[0]), int(cc[1])]
    roots.setdefault(r, []).append(np.array(cc) * STEP + lo[:2])
mes = max(roots.values(), key=len)
dis = [v for kk, v in roots.items() if v is not mes]
mx = np.mean(mes, 0)
dx = np.mean(dis[0], 0) if dis else -mx
xdir = np.append(mx - dx, 0)
xdir /= np.linalg.norm(xdir)
ydir = np.cross([0, 0, 1.0], xdir)
R2 = np.stack([xdir, ydir, [0, 0, 1.0]])
# buccal = -Y: of the two mesial canals, put one at -Y (MB) and keep a proper rotation
Q2 = Q @ R2.T
# CEJ ≈ the level of the widest crown minus ~7.5 mm of crown height: z = 0 at (top − 7.5)
Q2[:, 2] -= Q2[:, 2].max() - 7.5
lo, hi = Q2.min(0) - 0.6, Q2.max(0) + 0.6
shape = np.ceil((hi - lo) / STEP).astype(int) + 1
dentin = voxelize(Q2, F, lo, STEP, shape)
closed = nd.binary_closing(dentin, structure=nd.generate_binary_structure(3, 1), iterations=int(0.7 / STEP))
canal = nd.binary_opening(closed & ~dentin, iterations=1)
lab, n = nd.label(canal)
sizes = nd.sum(canal, lab, range(1, n + 1))
canal = np.isin(lab, 1 + np.nonzero(sizes > 300)[0])
sdf = sdf_from_mesh(Q2, F, lo, STEP, dentin)
zs = lo[2] + STEP * np.arange(shape[2])
xs = lo[0] + STEP * np.arange(shape[0])
ys = lo[1] + STEP * np.arange(shape[1])

# ---- centre lines: distance-weighted shortest paths from the orifice to the apical end of each canal
from scipy.sparse import coo_matrix  # noqa: E402
from scipy.sparse.csgraph import dijkstra  # noqa: E402

dt = nd.distance_transform_edt(canal) * STEP
idx = np.argwhere(canal)
lin = -np.ones(canal.shape, int)
lin[tuple(idx.T)] = np.arange(len(idx))
rows, cols, wts = [], [], []
for d in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1)]:
    j = idx + np.array(d)
    ok = np.all((j >= 0) & (j < np.array(canal.shape)), 1)
    a = idx[ok]
    b = j[ok]
    lb = lin[tuple(b.T)]
    m = lb >= 0
    la = lin[tuple(a[m].T)]
    lb = lb[m]
    length = np.linalg.norm(d) * STEP
    cost = length / (dt[tuple(a[m].T)] + dt[tuple(b[m].T)] + 0.01) ** 2
    rows += [la, lb]
    cols += [lb, la]
    wts += [cost, cost]
G = coo_matrix((np.concatenate(wts), (np.concatenate(rows), np.concatenate(cols))), shape=(len(idx), len(idx))).tocsr()
pts = lo + idx * STEP
# apical ends: lowest canal voxels per root canal, found as local minima of z among canal components below the furcation
zf = np.percentile(pts[:, 2], 55)
low = pts[:, 2] < zf
cl3, ncl = nd.label(canal & (zs[None, None, :] < zf))
ends = []
for ci in range(1, ncl + 1):
    sel = np.argwhere(cl3 == ci)
    if len(sel) < 80:
        continue
    q = sel[np.argmin(sel[:, 2])]
    ends.append(lin[tuple(q)])
# for each apical end: source = the most coronal voxel of the same connected canal component (its orifice)
labc, _ = nd.label(canal)
comp_of = labc[tuple(idx.T)]
lines = []
for e in ends:
    cid = comp_of[e]
    members = np.nonzero(comp_of == cid)[0]
    src = int(members[np.argmax(pts[members, 2])])
    dist, pred = dijkstra(G, indices=src, return_predecessors=True)
    path = []
    v = e
    while v >= 0 and v != src:
        path.append(pts[v])
        v = pred[v]
    path.append(pts[src])
    lines.append(np.array(path[::-1]))
# name them: mesial (x > 0) canals: MB (y < 0) and ML; distal: D
named = {}
for L in lines:
    a = L[-1]
    if a[0] > 0:
        named["MB" if a[1] < 0 else "ML"] = L
    else:
        named["D" if "D" not in named else "D2"] = L
# smooth the centre lines
from scipy.ndimage import gaussian_filter1d  # noqa: E402

cl_out = {k: gaussian_filter1d(v, 6, axis=0, mode="nearest").tolist() for k, v in named.items()}
np.savez_compressed(os.path.join(OUT, "l36.npz"), sdf=sdf, dentin=dentin, canal=canal, origin=lo, step=STEP,
                    V=Q2.astype(np.float32), F=F)
json.dump({"centerlines": cl_out, "length": LENGTH}, open(os.path.join(OUT, "l36.json"), "w"))
print("canals", {k: (len(v), np.round(v[-1], 2).tolist()) for k, v in named.items()}, flush=True)
print("dentin z", round(float(Q2[:, 2].min()), 2), round(float(Q2[:, 2].max()), 2))
