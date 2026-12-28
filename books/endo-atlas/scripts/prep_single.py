"""ENDODONTİ KLİNİK ATLASI · Chapter 1 · prepare a single-rooted micro-CT tooth (Melbourne Dental School, CC BY 4.0)
as an atlas voxel model in the format tissue3/specimen.py read (spec.npz, spec_sdf.npz, spec.json).

Input: the mel_pulp.py output (solid, pulp, origin, step in model units).
Frame: +Z occlusal/incisal along the long axis (PCA; the crown end is the end with the larger cross-section),
       +Y lingual, +X mesial, z = 0 at the labial CEJ (crown height below the incisal edge / cusp tip),
       length scaled to the textbook mean (Wheeler's Dental Anatomy) because the scan's units are not published.
Bucco-lingual direction: the major axis of the mid-root section (--bl root; canines, premolars) or the minor axis of
the incisal-third crown section (--bl crown; incisors, whose incisal edge runs mesio-distally). Labial/lingual and
mesial/distal signs are set by inspection of the debug sheet (--flip-y, --flip-x; recorded in spec.json).
Pulp: the main pulp space only (smaller pieces are segmentation debris at this resolution).

python prep_single.py <sp.npz> <out> --length 23.5 --crown 10.5 --bl crown|root [--flip-y] [--flip-x] [--step 0.04] [--bin 2]
       [--name "Maxillary right central incisor (FDI 11)"]
"""
import heapq
import json
import os
import sys

import numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes

args = sys.argv[1:]
SRC, OUT = args[0], args[1]
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d  # noqa: E731
STEP = float(opt("--step", "0.04"))
LENGTH, CROWN_H = float(opt("--length")), float(opt("--crown"))
BL = opt("--bl", "root")
os.makedirs(OUT, exist_ok=True)

d = np.load(SRC)
solid, pulp, o0, g = d["solid"], d["pulp"], d["origin"].astype(float), float(d["step"])
BIN = int(opt("--bin", "1"))  # 2: halve the voxel grid (large specimens; memory)
if BIN > 1:
    def _bin(m):
        sh = [n // BIN * BIN for n in m.shape]
        m = m[:sh[0], :sh[1], :sh[2]].reshape(sh[0] // BIN, BIN, sh[1] // BIN, BIN, sh[2] // BIN, BIN)
        return m.mean((1, 3, 5)) > 0.5
    solid, pulp = _bin(solid | pulp), _bin(pulp)
    solid &= ~pulp
    o0, g = o0 + 0.5 * g * (BIN - 1), g * BIN
# main pulp component only
lab, n = nd.label(pulp)
sz = np.bincount(lab.ravel()); sz[0] = 0
pulp = lab == sz.argmax()
solid = solid & ~pulp
idx = np.argwhere(solid | pulp)
P0 = o0 + g * idx
c0 = P0.mean(0)
w, ev = np.linalg.eigh(np.cov((P0[::7] - c0).T))
ax = ev[:, 2]
h = (P0 - c0) @ ax


def band(frac, width=0.04):
    hb = h.min() + frac * (h.max() - h.min())
    return P0[np.abs(h - hb) < width * (h.max() - h.min())]


def area(frac):
    return len(band(frac))


if area(0.15) > area(0.85):  # crown end must be +Z
    ax, h = -ax, -h
s = LENGTH / (h.max() - h.min())


def major_minor(frac):
    sel = band(frac) - c0
    sel = sel - np.outer(sel @ ax, ax)
    ww, vv = np.linalg.eigh(np.cov(sel.T))
    return vv[:, 2], vv[:, 1]  # largest, middle (both ⊥ ax)


if BL == "root":
    ybl, _ = major_minor(0.35)
else:
    _, ybl = major_minor(0.88)
ybl = ybl - (ybl @ ax) * ax
ybl /= np.linalg.norm(ybl)
if "--flip-y" in args:
    ybl = -ybl
xmd = np.cross(ybl, ax)
if "--flip-x" in args:
    xmd = -xmd
R = np.stack([xmd, ybl, ax])
ztop = h.max()
cej = ztop - CROWN_H / s


def sdf(mask):
    return ((nd.distance_transform_edt(~mask) - nd.distance_transform_edt(mask)) * g).astype(np.float32)


print("sdf (model units)", flush=True)
S_out = nd.gaussian_filter(sdf(solid | pulp), 0.8 / BIN)
S_pulp = nd.gaussian_filter(sdf(pulp), 0.6 / BIN)
del solid

Q = (P0[::5] - c0) @ R.T
Q[:, 2] -= cej
Q *= s
lo, hi = Q.min(0) - 0.6, Q.max(0) + 0.6
shape = tuple(np.ceil((hi - lo) / STEP).astype(int) + 1)


def resample(vol):
    out = np.empty(shape, np.float32)
    ii, jj = np.meshgrid(np.arange(shape[0]), np.arange(shape[1]), indexing="ij")
    for k in range(shape[2]):  # slice by slice (memory)
        q = np.stack([lo[0] + STEP * ii, lo[1] + STEP * jj, np.full(ii.shape, lo[2] + STEP * k)], -1).reshape(-1, 3) / s
        q[:, 2] += cej
        pm = c0 + q @ R
        out[:, :, k] = nd.map_coordinates(vol, ((pm - o0) / g).T, order=1, mode="nearest").reshape(ii.shape)
    return out


St = resample(S_out) * s
Sp = resample(S_pulp) * s
Sp = np.maximum(Sp, St + 0.03)
tooth, pul = St < 0, Sp < 0
xs, ys, zs = [lo[k] + STEP * np.arange(shape[k]) for k in range(3)]
print("grid", shape, "pulp mm3", round(pul.sum() * STEP ** 3, 2), "tooth mm3", round(tooth.sum() * STEP ** 3, 1), flush=True)

# canal centre line: Dijkstra through the pulp (cost = 1 / distance to the wall) from the chamber top to the apex
dt = nd.distance_transform_edt(pul) * STEP
pts = np.argwhere(pul)
pid = -np.ones(shape, np.int64); pid[tuple(pts.T)] = np.arange(len(pts))
src = int(np.argmax(np.where(pts[:, 2] > np.percentile(pts[:, 2], 97), dt[tuple(pts.T)], -1)))
dst = int(np.argmin(pts[:, 2]))
nb = [(a, b, c) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
dist = np.full(len(pts), np.inf); dist[src] = 0; pred = -np.ones(len(pts), np.int64)
hq = [(0.0, src)]
while hq:
    dd, v = heapq.heappop(hq)
    if dd > dist[v]:
        continue
    if v == dst:
        break
    p = pts[v]
    for a, b, c in nb:
        q = p + (a, b, c)
        if (q < 0).any() or (q >= shape).any():
            continue
        u = pid[tuple(q)]
        if u < 0:
            continue
        nd_ = dd + np.sqrt(a * a + b * b + c * c) / (dt[tuple(q)] + 0.02)
        if nd_ < dist[u]:
            dist[u], pred[u] = nd_, v
            heapq.heappush(hq, (nd_, u))
path, v = [], dst
while v >= 0:
    path.append(lo + STEP * pts[v]); v = pred[v]
cl = nd.gaussian_filter1d(np.array(path[::-1]), 5, axis=0, mode="nearest")
L = float(np.linalg.norm(np.diff(cl, axis=0), axis=1).sum())

# apical foramen: extend the apical tangent to the root surface
tan = cl[-1] - cl[-15]; tan /= np.linalg.norm(tan)
fo = cl[-1]
for k in range(1, 200):
    q = cl[-1] + tan * 0.02 * k
    ijk = np.round((q - lo) / STEP).astype(int)
    if (ijk < 0).any() or (ijk >= shape).any() or St[tuple(ijk)] > 0:
        break
    fo = q
# orifice: where the canal first narrows below the chamber (radius < 0.6 × chamber radius) under the CEJ
rad = np.array([dt[tuple(np.clip(np.round((q - lo) / STEP).astype(int), 0, np.array(shape) - 1))] for q in cl])
ich = int(np.argmax(rad * (cl[:, 2] > -2)))
io = ich + int(np.argmax((rad[ich:] < 0.6 * rad[ich]) & (cl[ich:, 2] < 0.5)))
v_, f_, _, _ = marching_cubes(St, 0.0)
T = (lo + v_ * STEP).astype(np.float32)
v_, f2, _, _ = marching_cubes(Sp, 0.0)
Pp = (lo + v_ * STEP).astype(np.float32)
lm = {"name": opt("--name", ""), "length": LENGTH, "crown_height": CROWN_H, "scale_mm_per_unit": s, "step": STEP,
      "origin": lo.tolist(), "bl_axis_rule": BL, "flip_y": "--flip-y" in args, "flip_x": "--flip-x" in args,
      "centerline": cl[::4].tolist(), "canal_length": L, "orifice": cl[io].tolist(), "chamber": cl[ich].tolist(),
      "apex": cl[-1].tolist(), "foramen": fo.tolist(), "top": float(zs[np.nonzero(tooth.any((0, 1)))[0].max()]),
      "pulp_mm3": float(pul.sum() * STEP ** 3), "tooth_mm3": float(tooth.sum() * STEP ** 3),
      "frame": "+Z incisal, +Y lingual, +X mesial, z=0 labial CEJ",
      "source": "Melbourne Dental School micro-CT, CC BY 4.0"}
np.savez_compressed(os.path.join(OUT, "spec.npz"), tooth=tooth, pulp=pul, origin=lo, step=STEP, T=T, FT=f_.astype(np.int64),
                    Pp=Pp, FP=f2.astype(np.int64))
np.savez_compressed(os.path.join(OUT, "spec_sdf.npz"), tooth=St.astype(np.float32), pulp=Sp.astype(np.float32))
json.dump(lm, open(os.path.join(OUT, "spec.json"), "w"), indent=1)

# debug sheet: labial view, mesial view, sections at incisal third, CEJ, mid-root (axes: +X right, +Y up)
from PIL import Image, ImageDraw  # noqa: E402

def view(a):
    im = ((tooth.any(a) * 150) + (pul.any(a) * 100)).astype(np.uint8)
    return np.transpose(im)[::-1]


tiles = [view(1), view(0)]
for z in (CROWN_H * 0.7, 0.0, -LENGTH * 0.3):
    k = int(round((z - lo[2]) / STEP))
    tiles.append((tooth[:, :, k] * 150 + pul[:, :, k] * 100).astype(np.uint8).T[::-1])
hmax = max(t.shape[0] for t in tiles)
sheet = Image.new("L", (sum(t.shape[1] + 20 for t in tiles), hmax), 0)
x = 0
for t in tiles:
    sheet.paste(Image.fromarray(t), (x, hmax - t.shape[0])); x += t.shape[1] + 20
dr = ImageDraw.Draw(sheet)
dr.text((4, 4), "labial view (+X right) | mesial view (+Y right) | sections: +X right, +Y up", fill=255)
sheet.save(os.path.join(OUT, "debug.png"))
print(json.dumps({k: lm[k] for k in ("canal_length", "orifice", "apex", "foramen", "pulp_mm3", "tooth_mm3")}, indent=0))
