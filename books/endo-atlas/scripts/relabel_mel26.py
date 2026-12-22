"""Name the canals of the micro-CT 26 (run after prep_mel26.py; rewrites u26.json: canal_mid, orifice, apex, mb_canals).

In this specimen the roots separate only ≈6.5 mm below the CEJ, so canals are identified in a cut 1.5 mm below
the furcation, root by root (the roots are distinct components there): palatal = +Y root, MB = the buccal root
on the mesial (+X) side (buccolingually wider, checked in prep_mel26), DB = the other. The MB root of this tooth
holds one ribbon-shaped canal that splits only briefly (isthmus); if a second MB canal is not separate over
≥1 mm it is recorded as absent (mb_canals = 1) and MB_b = MB_a.
python relabel_mel26.py <atlas06>
"""
import json
import os
import sys

import numpy as np
import scipy.ndimage as nd

D = sys.argv[1]
d = np.load(os.path.join(D, "u26.npz"))
lm = json.load(open(os.path.join(D, "u26.json")))
tooth, pulp, o, st = d["tooth"] | d["pulp"], d["pulp"], d["origin"], float(d["step"])
kz = lambda z: int(round((z - o[2]) / st))  # noqa: E731
xy = lambda i, j: np.array([o[0] + st * i, o[1] + st * j])  # noqa: E731

# furcation: first level (apically) with three separate roots
zf = None
for z in np.arange(-3.0, -12.0, -0.1):
    lab, n = nd.label(tooth[:, :, kz(z)])
    if sum(1 for c in range(1, n + 1) if (lab == c).sum() * st * st > 1.0) == 3:
        zf = round(float(z), 2)
        break
zc = zf - 1.5
print("roots separate at z", zf, "→ naming level", zc)


def roots_at(z):
    lab, n = nd.label(tooth[:, :, kz(z)])
    out = []
    for c in range(1, n + 1):
        m = lab == c
        if m.sum() * st * st > 1.0:
            ii, jj = np.nonzero(m)
            out.append({"m": m, "c": xy(ii.mean(), jj.mean())})
    out.sort(key=lambda r: r["c"][1])
    P = out[2]
    DB, MB = sorted(out[:2], key=lambda r: lm["mesial_sign"] * r["c"][0])
    return {"MB": MB, "DB": DB, "P": P}


def canals(root, z, min_vox=8):
    lab, n = nd.label(pulp[:, :, kz(z)] & root["m"])
    res = []
    for c in range(1, n + 1):
        ii, jj = np.nonzero(lab == c)
        if len(ii) >= min_vox:
            res.append((len(ii), xy(ii.mean(), jj.mean())))
    return sorted(res, key=lambda t: -t[0])


R = roots_at(zc)
mid = {k: [*canals(R[k], zc)[0][1], zc] for k in ("MB", "DB", "P")}
# a second MB canal: two separate canals in the MB root over ≥ 1 mm of consecutive levels
run, best, two = 0, 0, None
for z in np.arange(zf, -11.0, -0.1):
    c = canals(roots_at(z)["MB"] if z <= zf else R["MB"], z)
    if len(c) >= 2:
        run += 1
        if run > best:
            best, two = run, (z, c)
    else:
        run = 0
mb_canals = 2 if best * 0.1 >= 1.0 else 1
print("longest run with two MB canals: %.1f mm → MB canals %d" % (best * 0.1, mb_canals))


def track(p0, z0, z1):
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
        if a > 2.0 or (prev is not None and a > 1.6 * prev and a > 0.25):
            break
        prev = a
        cur = xy(ci.mean(), cj.mean())
        last = [*cur, float(z)]
    return last


def apex(root):
    m = nd.binary_dilation(root["m"], iterations=14)
    for k in range(tooth.shape[2]):
        s = pulp[:, :, k] & m
        if s.any():
            ii, jj = np.nonzero(s)
            return [*xy(ii.mean(), jj.mean()), float(o[2] + st * k)]


ori = {k: track(np.array(v[:2]), v[2], 2.0) for k, v in mid.items()}
ap = {k: apex(R[k]) for k in ("MB", "DB", "P")}
cm = {"MB_a": mid["MB"], "DB": mid["DB"], "P": mid["P"]}
oo = {"MB_a": ori["MB"], "DB": ori["DB"], "P": ori["P"]}
aa = {"MB_a": ap["MB"], "DB": ap["DB"], "P": ap["P"]}
if mb_canals == 2:
    z2, c2 = two
    pts = sorted([c[1] for c in c2[:2]], key=lambda q: q[1])
    cm["MB_a"], cm["MB_b"] = [*pts[0], z2], [*pts[1], z2]
    oo["MB_a"], oo["MB_b"] = track(pts[0], z2, 2.0), track(pts[1], z2, 2.0)
else:
    cm["MB_b"], oo["MB_b"] = cm["MB_a"], oo["MB_a"]
aa["MB_b"] = aa["MB_a"]
lm.update({"canal_mid": cm, "orifice": oo, "apex": aa, "mb_canals": mb_canals, "furcation_z": zf,
           "naming": "relabel_mel26.py: roots named 1.5 mm below the furcation; MB = mesial buccal root"})
json.dump(lm, open(os.path.join(D, "u26.json"), "w"), indent=1)
print(json.dumps({k: lm[k] for k in ("canal_mid", "orifice", "apex", "mb_canals")}, indent=0))
