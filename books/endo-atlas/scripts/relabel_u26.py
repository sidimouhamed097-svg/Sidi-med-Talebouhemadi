"""Name the roots and canals of the u26 model from its pulp volume (run after prep_u26.py).

python relabel_u26.py <dir>    (rewrites <dir>/u26.json: mesial_sign, apex, orifice, canal_mid)

prep_u26 named the mesiobuccal root as the one whose two apical termini lie closest together.
In this specimen that is wrong: the distobuccal canal forks just short of its apex, while the
mesiobuccal root holds two separate canals (MB1, MB2) that join apically (Vertucci type II).
The robust cue is the canal count across the root: the buccal root that shows two canals in its
cross-sections is the MB root. Mesial = the side of the MB root.
"""
import json
import os
import sys

import numpy as np
import scipy.ndimage as nd

D = sys.argv[1]
d = np.load(os.path.join(D, "u26.npz"))
lm = json.load(open(os.path.join(D, "u26.json")))
tooth, pulp, o, st = d["tooth"], d["pulp"], d["origin"], float(d["step"])
zs = o[2] + st * np.arange(tooth.shape[2])
kz = lambda z: int(round((z - o[2]) / st))  # noqa: E731
xy = lambda i, j: np.array([o[0] + st * i, o[1] + st * j])  # noqa: E731

# roots in a mid-root cut
lab, n = nd.label(tooth[:, :, kz(-7.0)])
roots = []
for c in range(1, n + 1):
    ii, jj = np.nonzero(lab == c)
    if len(ii) > 200:
        roots.append({"mask": lab == c, "c": xy(ii.mean(), jj.mean())})
assert len(roots) == 3, len(roots)
roots.sort(key=lambda r: r["c"][1])  # palatal root = largest y
P = roots[2]
buc = roots[:2]


def canals_in(root, z):
    m = pulp[:, :, kz(z)] & nd.binary_dilation(root["mask"], iterations=6)
    lab, n = nd.label(m)
    out = []
    for c in range(1, n + 1):
        ii, jj = np.nonzero(lab == c)
        if len(ii) >= 3:
            out.append(xy(ii.mean(), jj.mean()))
    return out


cnt = [np.median([len(canals_in(r, z)) for z in np.arange(-8.0, -3.9, 0.25)]) for r in buc]
print("canals per buccal root (median over the middle third):", cnt)
MBr, DBr = (buc[0], buc[1]) if cnt[0] > cnt[1] else (buc[1], buc[0])
MS = 1 if MBr["c"][0] > DBr["c"][0] else -1


def apex(root):
    m = nd.binary_dilation(root["mask"], iterations=10)
    best = None
    for k in range(tooth.shape[2]):
        if zs[k] > -7.0:
            break
        s = pulp[:, :, k] & m
        if s.any():
            ii, jj = np.nonzero(s)
            return [*xy(ii.mean(), jj.mean()), float(zs[k])]
    return best


def track(p0, z0, z1):
    """follow one canal from height z0 up to z1 by slice overlap; returns the last centre"""
    cur, last, prev = p0, [*p0, z0], None
    for z in np.arange(z0, z1, st):
        lab, n = nd.label(pulp[:, :, kz(z)])
        i, j = np.round((cur - o[:2]) / st).astype(int)
        if n == 0:
            break
        ii, jj = np.nonzero(lab)
        dd = (ii - i) ** 2 + (jj - j) ** 2
        c = lab[ii[np.argmin(dd)], jj[np.argmin(dd)]]
        if np.sqrt(dd.min()) * st > 0.6:
            break
        ci, cj = np.nonzero(lab == c)
        a = len(ci) * st * st
        if a > 2.0 or (prev is not None and a > 1.6 * prev and a > 0.25):  # merged / reached the chamber
            break
        prev = a
        cur = xy(ci.mean(), cj.mean())
        last = [*cur, float(z)]
    return last


zf = None
area = pulp.sum((0, 1)) * st * st
mid = {}
mbc = sorted(canals_in(MBr, -6.0), key=lambda c: c[1])  # MB1 = more buccal (smaller y)
assert len(mbc) >= 2, mbc
mid["MB_a"], mid["MB_b"] = [*mbc[0], -6.0], [*mbc[-1], -6.0]
mid["DB"] = [*canals_in(DBr, -6.0)[0], -6.0]
mid["P"] = [*canals_in(P, -6.0)[0], -6.0]
ori = {k: track(np.array(v[:2]), -6.0, 2.0) for k, v in mid.items()}
ap = {"MB_a": apex(MBr), "DB": apex(DBr), "P": apex(P)}
ap["MB_b"] = ap["MB_a"]  # MB2 joins MB1 before the foramen
lm.update({"mesial_sign": MS, "apex": ap, "orifice": ori, "canal_mid": mid,
           "naming": "relabel_u26.py: MB root = buccal root with two canals; MB1 buccal, MB2 palatal; joined apically"})
json.dump(lm, open(os.path.join(D, "u26.json"), "w"), indent=1)
print(json.dumps({k: lm[k] for k in ("mesial_sign", "orifice", "apex")}, indent=0))
