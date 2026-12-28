"""v3 step 2/3: rasterise the merged surface (model units) to a voxel grid and label the regions it encloses.
python mel_vox.py <merged.npz> <out.npz> <voxel, model units: 1.25> <dilation: 0 = watertight scan surface>"""
import sys, numpy as np
from scipy import ndimage as nd
d = np.load(sys.argv[1]); V, F = d["V"], d["F"]; g = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
o = V.min(0) - 4 * g
shape = tuple(((V.max(0) - o) / g).astype(int) + 6)
print("grid", shape)
P = [V] + [(V[F[:, 0]] * a + V[F[:, 1]] * b + V[F[:, 2]] * (1 - a - b)) for a, b in ((1/3, 1/3), (0.6, 0.2), (0.2, 0.6), (0.2, 0.2), (0.45, 0.45), (0.45, 0.1), (0.1, 0.45), (0.8, 0.1), (0.1, 0.8), (0.1, 0.1))]
P = np.concatenate(P)
idx = np.floor((P - o) / g).astype(int)
surf = np.zeros(shape, bool); surf[idx[:, 0], idx[:, 1], idx[:, 2]] = True
el = [(np.linalg.norm(V[F[:, i]] - V[F[:, j]], axis=1)).max() for i, j in ((0, 1), (1, 2), (0, 2))]
print("max edge", max(el), "voxel", g)
surf = nd.binary_dilation(surf, iterations=int(sys.argv[4]) if len(sys.argv) > 4 else 1) if (len(sys.argv) <= 4 or int(sys.argv[4]) > 0) else surf
lab, n = nd.label(~surf)
sizes = np.bincount(lab.ravel())
out_lab = lab[0, 0, 0]
comps = [(int(sizes[i]), i) for i in range(1, n + 1) if i != out_lab]
comps.sort(reverse=True)
print("interior components (voxels):", comps[:8])
np.savez_compressed(sys.argv[2], lab=lab.astype(np.int32), surf=surf, origin=o, step=g, comps=np.array(comps))
