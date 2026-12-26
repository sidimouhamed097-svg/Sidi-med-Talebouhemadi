"""ENDODONTİ KLİNİK ATLASI · v3 · export the micro-CT 26 (prep_mel26.py output) in the page-3 (l36) format, so the
whole sample shows one real specimen: anatomy (p1), access (p2), shaping of its mesiobuccal canal (p3).

l36.npz: sdf = dentin SDF (pulp space counts as outside), dentin, canal (= pulp space), origin, step.
l36.json: centre lines (chamber → apical end) for MB (= MB canal, the ribbon canal of this specimen), DB, P.
Frame as prep_mel26: +X mesial, -Y buccal, +Z occlusal, CEJ z = 0.
python u26_as_l36.py <atlas06 dir> <out dir> [access_sdf.npz]
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

D, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
d = np.load(os.path.join(D, "u26.npz"))
sd = np.load(os.path.join(D, "u26_sdf.npz"))
lm = json.load(open(os.path.join(D, "u26.json")))
lo, st = d["origin"], float(d["step"])
canal = d["pulp"]
S = np.maximum(sd["tooth"], -sd["pulp"]).astype(np.float32)
if len(sys.argv) > 3:  # the page-2 access cavity (render3_p2.py access_sdf.npz): page 3 starts from the opened tooth
    acc = np.load(sys.argv[3])["acc"].astype(np.float32)
    S = np.maximum(S, -acc)
    canal = canal | ((acc < 0) & (sd["tooth"] < 0))
dentin = S < 0

dt = nd.distance_transform_edt(canal) * st
idx = np.argwhere(canal)
lin = -np.ones(canal.shape, int)
lin[tuple(idx.T)] = np.arange(len(idx))
rows, cols, wts = [], [], []
for dd in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1), (0, 1, -1),
           (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1)]:
    j = idx + np.array(dd)
    ok = np.all((j >= 0) & (j < np.array(canal.shape)), 1)
    a, b = idx[ok], j[ok]
    lb = lin[tuple(b.T)]
    m = lb >= 0
    la, lb = lin[tuple(a[m].T)], lb[m]
    cost = np.linalg.norm(dd) * st / (dt[tuple(a[m].T)] + dt[tuple(b[m].T)] + 0.01) ** 2
    rows += [la, lb]; cols += [lb, la]; wts += [cost, cost]
G = coo_matrix((np.concatenate(wts), (np.concatenate(rows), np.concatenate(cols))), shape=(len(idx), len(idx))).tocsr()
pts = lo + idx * st
src = int(np.argmax(dt[tuple(idx.T)]))  # widest point of the pulp chamber
dist, pred = dijkstra(G, indices=src, return_predecessors=True)
out = {}
for nm, key in (("MB", "MB_a"), ("DB", "DB"), ("P", "P")):
    a = np.array(lm["apex"][key])
    near = np.argsort(np.linalg.norm(pts - a, axis=1))[:40]
    e = near[np.argmin(pts[near, 2])]
    path, v = [], e
    while v >= 0 and v != src:
        path.append(pts[v]); v = pred[v]
    path.append(pts[src])
    L = np.array(path[::-1])
    L = gaussian_filter1d(L, 6, axis=0, mode="nearest")
    # straight-line access: replace the chamber part by the canal's coronal direction extended out of the tooth
    zo = float(lm["orifice"][key][2])
    i0 = int(np.argmax(L[:, 2] < zo))
    i1 = int(np.argmax(L[:, 2] < zo - 2.5))
    dirn = L[i0] - L[i1]
    dirn /= np.linalg.norm(dirn)
    ztop = float(lo[2] + st * np.nonzero(dentin.any((0, 1)))[0].max()) + 3.0
    # the file must leave the tooth through the access opening, never through intact tooth: among directions within
    # 40° of the canal's coronal direction, take the one whose straight path to the occlusal level crosses the least
    # hard tissue (then the one closest to the canal direction)
    from scipy.ndimage import map_coordinates
    best = None
    for tilt in np.radians(np.arange(0, 41, 2.5)):
        for az in np.radians(np.arange(0, 360, 15)):
            a = np.cross(dirn, [0, 0, 1.0]); a = a / (np.linalg.norm(a) + 1e-9); b = np.cross(dirn, a)
            dv = np.cos(tilt) * dirn + np.sin(tilt) * (np.cos(az) * a + np.sin(az) * b)
            if dv[2] < 0.5:
                continue
            ts = np.arange(0.3, (ztop - L[i0][2]) / dv[2], 0.1)
            q = L[i0][None] + ts[:, None] * dv[None]
            v = map_coordinates(S, ((q - lo) / st).T, order=1, cval=1.0)
            cost = float((v < -0.05).sum()) * 0.1 + 0.02 * np.degrees(tilt)
            if best is None or cost < best[0]:
                best = (cost, dv, np.degrees(tilt))
    dirn = best[1]
    print(nm, "access direction tilt", round(best[2], 1), "hard tissue crossed mm", round(best[0] - 0.02 * best[2], 2))
    n_up = int((ztop - L[i0][2]) / (dirn[2] * 0.05))
    up = L[i0] + dirn[None] * (0.05 * np.arange(n_up, 0, -1))[:, None]
    L = np.concatenate([up, L[i0:]])
    out[nm] = L.tolist()
    print(nm, "points", len(L), "length", round(float(np.linalg.norm(np.diff(L, axis=0), axis=1).sum()), 2), "end", L[-1].round(2))
np.savez_compressed(os.path.join(OUT, "l36.npz"), sdf=S, dentin=dentin, canal=canal, origin=lo, step=st)
json.dump({"centerlines": out, "length": lm["length"], "source": lm.get("source"), "tooth": "26 (micro-CT)"},
          open(os.path.join(OUT, "l36.json"), "w"))
