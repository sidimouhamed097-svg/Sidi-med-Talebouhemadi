"""ENDODONTİ KLİNİK ATLASI · v3 · prepare the micro-CT maxillary first molar as the atlas voxel model.

Source: "Left maxillary first permanent molar (FDI 26)", Melbourne Dental School (Sketchfab: Ritasodontology),
scanned with a Bruker Skyscan desktop micro-CT, CC BY 4.0. The published surface holds the outer tooth surface and
the pulp-space walls (the pulp is open to the outside only through the apical foramina).

Steps (mel_merge.py → mel_vox.py 1.25 0 → mel_pulp.py 5 → this script): merge the mesh parts → rasterize the surface at
1.25 model units, no dilation → hard tissue = the enclosed solid; pulp space = the cavity that a 5-voxel morphological
closing seals at the foramina (canal fragments kept) → anatomical frame:
  +Z occlusal along the long axis (crown end = the end nearest the pulp chamber), CEJ at z = 0,
  +Y palatal, mesial = mesial_sign · X (the tooth is never mirrored), length scaled to 20.5 mm
  (the model's own length is 818 units ≈ 25 µm voxels; 20.5 mm is the textbook mean).
Mesial is fixed by chirality (left tooth: mesial = palatal × occlusal); the canal names written here are provisional:
run relabel_mel26.py afterwards (names the roots below the furcation and counts MB canals).

Writes <out>/u26.npz, u26.json, u26_sdf.npz in the same format as prep_u26.py + relabel_u26.py.
python prep_mel26.py <u26sp.npz from the voxel step> <out> [--step 0.05]
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage as nd
from skimage.measure import marching_cubes

args = sys.argv[1:]
SRC, OUT = args[0], args[1]
STEP = float(args[args.index("--step") + 1]) if "--step" in args else 0.05
LENGTH, CROWN_H = 20.5, 7.0  # mm; CEJ ≈ 7 mm below the highest cusp (mean buccal crown height ≈ 7.5 mm)
os.makedirs(OUT, exist_ok=True)

d = np.load(SRC)
solid, pulp, o0, g = d["solid"], d["pulp"], d["origin"].astype(float), float(d["step"])
idx = np.argwhere(solid | pulp)
P0 = o0 + g * idx
c0 = P0.mean(0)
w, ev = np.linalg.eigh(np.cov((P0[::7] - c0).T))
ax = ev[:, 2]
h = (P0 - c0) @ ax
_t = np.cross(ax, [1.0, 0, 0]); _t /= np.linalg.norm(_t); _b = np.cross(ax, _t)


def _ncomp(frac):
    """separate cross-section parts in a 0.5-unit band at a fractional height"""
    hb = h.min() + frac * (h.max() - h.min())
    sel = P0[np.abs(h - hb) < 2 * g]
    uv = np.round(np.stack([(sel - c0) @ _t, (sel - c0) @ _b], 1) / g).astype(int)
    uv -= uv.min(0)
    m = np.zeros(uv.max(0) + 1, bool); m[uv[:, 0], uv[:, 1]] = True
    lab, n = nd.label(m)
    return int((np.bincount(lab.ravel())[1:] > 40).sum())


lo_n, hi_n = _ncomp(0.2), _ncomp(0.8)
print("cross-section parts at 20 % / 80 % of the axis:", lo_n, hi_n, flush=True)
if hi_n > lo_n:  # the root end (several parts) must be apical (-Z)
    ax = -ax
    h = -h
s = LENGTH / (h.max() - h.min())

# provisional frame (any x, y ⊥ ax) to find the roots
t = np.cross(ax, [1.0, 0, 0]); t /= np.linalg.norm(t)
b = np.cross(ax, t)
R0 = np.stack([t, b, ax])
ztop = h.max()


def to_frame(R, P, cej):
    Q = (P - c0) @ R.T
    Q[:, 2] -= cej
    return Q * s


def resample(R, cej, vol_sdf, lo, shape):
    """sample a model-unit field on the new mm grid"""
    ii = np.stack(np.meshgrid(*[np.arange(n) for n in shape], indexing="ij"), -1).reshape(-1, 3)
    Q = lo + STEP * ii
    Q = Q / s
    Q[:, 2] += cej
    Pm = c0 + Q @ R
    vi = (Pm - o0) / g
    return nd.map_coordinates(vol_sdf, vi.T, order=1, mode="nearest").reshape(shape).astype(np.float32)


def sdf(mask):
    return ((nd.distance_transform_edt(~mask) - nd.distance_transform_edt(mask)) * g).astype(np.float32)


print("sdf (model units)", flush=True)
hard = solid | pulp  # the outer envelope (pulp inside)
S_out = nd.gaussian_filter(sdf(hard), 0.8)
S_pulp = nd.gaussian_filter(sdf(pulp), 0.6)

cej = ztop - CROWN_H / s
# bounds in the provisional frame
Q = to_frame(R0, P0[::5], cej)
lo, hi = Q.min(0) - 0.6, Q.max(0) + 0.6
shape = tuple(np.ceil((hi - lo) / STEP).astype(int) + 1)
St = resample(R0, cej, S_out, lo, shape) * s
Sp = resample(R0, cej, S_pulp, lo, shape) * s
tooth, pul = St < 0, (Sp < 0) & (St < 0)
zs = lo[2] + STEP * np.arange(shape[2])
kz = lambda z: int(round((z - lo[2]) / STEP))  # noqa: E731
xy = lambda i, j: np.array([lo[0] + STEP * i, lo[1] + STEP * j])  # noqa: E731

# roots in a mid-root cut: the highest level (below the furcation) where three roots are separate
ncomp = {}
for zz in np.arange(-3.0, -12.0, -0.25):
    l_, n_ = nd.label(tooth[:, :, kz(zz)])
    ncomp[round(zz, 2)] = int(sum(1 for c in range(1, n_ + 1) if (l_ == c).sum() * STEP ** 2 > 1.0))
print("roots per level", ncomp, flush=True)
from PIL import Image as _I
_I.fromarray(np.concatenate([(tooth[:, :, kz(z)] * 160 + pul[:, :, kz(z)] * 95).astype(np.uint8) for z in (2, -1, -4, -7, -10)], 1)).save("/tmp/claude-0/s/315776289570/scratchpad/mel/slices.png")
_I.fromarray(((tooth.sum(0) > 0) * 160 + (pul.sum(0) > 0) * 95).astype(np.uint8).T[::-1]).save("/tmp/claude-0/s/315776289570/scratchpad/mel/side.png")
three = [z for z, c in ncomp.items() if c == 3]
zcut = max(three) - 1.5 if three else -7.0
print("zcut", zcut, flush=True)
lab, n = nd.label(tooth[:, :, kz(zcut)])
roots = []
for c in range(1, n + 1):
    ii, jj = np.nonzero(lab == c)
    if len(ii) * STEP ** 2 > 1.0:
        roots.append({"mask": lab == c, "c": xy(ii.mean(), jj.mean())})
print("roots at", zcut, ":", len(roots), [r["c"].round(2).tolist() for r in roots], flush=True)
assert len(roots) == 3
C = np.array([r["c"] for r in roots])
D = np.linalg.norm(C[:, None] - C[None], axis=2)
pal = int(np.argmax(D.sum(1)))
buc = [roots[i] for i in range(3) if i != pal]


def canals_in(mask, k, dil=6):
    m = pul[:, :, k] & nd.binary_dilation(mask, iterations=dil)
    lab, n = nd.label(m)
    out = []
    for c in range(1, n + 1):
        ii, jj = np.nonzero(lab == c)
        if len(ii) >= 3:
            out.append(xy(ii.mean(), jj.mean()))
    return out


def root_mask(r, z):
    lab, _ = nd.label(tooth[:, :, kz(z)])
    i, j = np.round((r["c"] - lo[:2]) / STEP).astype(int)
    v = lab[i, j]
    if v == 0:
        ii, jj = np.nonzero(lab)
        k = np.argmin((ii - i) ** 2 + (jj - j) ** 2)
        v = lab[ii[k], jj[k]]
    return lab == v


ypal = roots[pal]["c"] - (buc[0]["c"] + buc[1]["c"]) / 2
ypal /= np.linalg.norm(ypal)
# the source labels the specimen FDI 26 (a LEFT maxillary molar). For a left maxillary tooth (mesial, palatal, occlusal)
# is a right-handed triple, so mesial = palatal × occlusal; scan data keep their real chirality (never mirrored).
xmes = np.array([ypal[1], -ypal[0]])
R2 = np.array([[xmes[0], xmes[1], 0], [ypal[0], ypal[1], 0], [0, 0, 1.0]])
MS = 1
for r in buc:  # check: the MB root is the buccolingually wider one
    ii, jj = np.nonzero(r["mask"])
    P2 = np.stack([lo[0] + STEP * ii, lo[1] + STEP * jj], 1)
    r["bl"] = float(np.ptp(P2 @ ypal)); r["md"] = float(np.ptp(P2 @ xmes)); r["x"] = float(r["c"] @ xmes)
print("buccal roots (mesial coord, BL width, MD width):", [(round(r["x"], 2), round(r["bl"], 2), round(r["md"], 2)) for r in buc], flush=True)
R = R2 @ R0
print("mesial_sign", MS, flush=True)

# final grid
Q = to_frame(R, P0[::5], cej)
lo, hi = Q.min(0) - 0.6, Q.max(0) + 0.6
shape = tuple(np.ceil((hi - lo) / STEP).astype(int) + 1)
St = resample(R, cej, S_out, lo, shape) * s
Sp = resample(R, cej, S_pulp, lo, shape) * s
Sp = np.maximum(Sp, St + 0.03)  # pulp strictly inside
tooth, pul = St < 0, Sp < 0
zs = lo[2] + STEP * np.arange(shape[2])
# drop sealed fissure pockets: pulp-space pieces apart from the main pulp that lie in the crown (z > 0)
_l, _n = nd.label(pul)
_sz = np.bincount(_l.ravel()); _sz[0] = 0
_zmax = nd.maximum(np.broadcast_to(zs, shape), _l, index=np.arange(_n + 1))
_drop = (np.arange(_n + 1) != _sz.argmax()) & (np.asarray(_zmax) > 0.0)
_drop[0] = False
_rm = nd.binary_dilation(_drop[_l], iterations=3)
print("dropped crown pockets:", int(_drop.sum()), flush=True)
Sp = np.where(_rm, np.maximum(Sp, 0.1), Sp).astype(np.float32)
pul = Sp < 0
print("grid", shape, "pulp vol mm3", round(pul.sum() * STEP ** 3, 1), "tooth vol mm3", round(tooth.sum() * STEP ** 3, 1), flush=True)

# meshes (marching cubes; the atlas code uses them for landmarks and KD trees)
v, f, _, _ = marching_cubes(St, 0.0)
T = (lo + v * STEP).astype(np.float32)
v, f2, _, _ = marching_cubes(Sp, 0.0)
Pp = (lo + v * STEP).astype(np.float32)
FT, FP = f.astype(np.int64), f2.astype(np.int64)
# crown surface: above the cervical line (curved ≈ 1 mm occlusally on the proximal surfaces)
rx = np.percentile(np.abs(T[:, 0]), 98)
crown_pts = T[T[:, 2] > 1.0 * (T[:, 0] / rx) ** 2 - 0.35]

# naming (as relabel_u26.py)
roots = []
lab, n = nd.label(tooth[:, :, kz(zcut)])
for c in range(1, n + 1):
    ii, jj = np.nonzero(lab == c)
    if len(ii) * STEP ** 2 > 1.0:
        roots.append({"mask": lab == c, "c": xy(ii.mean(), jj.mean())})
roots.sort(key=lambda r: r["c"][1])
Pr = roots[2]
b2 = sorted(roots[:2], key=lambda r: MS * r["c"][0])
DBr, MBr = b2[0], b2[1]


def apex(root):
    m = nd.binary_dilation(root["mask"], iterations=12)
    for k in range(shape[2]):
        if zs[k] > zcut:
            break
        sl = pul[:, :, k] & m
        if sl.any():
            ii, jj = np.nonzero(sl)
            return [*xy(ii.mean(), jj.mean()), float(zs[k])]


def track(p0, z0, z1):
    cur, last, prev = p0, [*p0, z0], None
    for z in np.arange(z0, z1, STEP):
        lab, n = nd.label(pul[:, :, kz(z)])
        i, j = np.round((cur - lo[:2]) / STEP).astype(int)
        if n == 0:
            break
        ii, jj = np.nonzero(lab)
        dd = (ii - i) ** 2 + (jj - j) ** 2
        c = lab[ii[np.argmin(dd)], jj[np.argmin(dd)]]
        if np.sqrt(dd.min()) * STEP > 0.6:
            break
        ci, cj = np.nonzero(lab == c)
        a = len(ci) * STEP * STEP
        if a > 2.0 or (prev is not None and a > 1.6 * prev and a > 0.25):
            break
        prev = a
        cur = xy(ci.mean(), cj.mean())
        last = [*cur, float(z)]
    return last


zm = -6.0
mbc = sorted(canals_in(root_mask(MBr, zm), kz(zm)), key=lambda c: c[1])
mid = {}
if len(mbc) >= 2:
    mid["MB_a"], mid["MB_b"] = [*mbc[0], zm], [*mbc[-1], zm]
else:
    for zz in np.arange(-4.0, -1.5, 0.25):
        mbc = sorted(canals_in(root_mask(MBr, zz), kz(zz)), key=lambda c: c[1])
        if len(mbc) >= 2:
            mid["MB_a"], mid["MB_b"] = [*mbc[0], zz], [*mbc[-1], zz]
            break
mid["DB"] = [*canals_in(root_mask(DBr, zm), kz(zm))[0], zm]
mid["P"] = [*canals_in(root_mask(Pr, zm), kz(zm))[0], zm]
ori = {k: track(np.array(v[:2]), v[2], 2.0) for k, v in mid.items()}
ap = {"MB_a": apex(MBr), "DB": apex(DBr), "P": apex(Pr)}
ap["MB_b"] = ap["MB_a"]
lm = {"apex": ap, "orifice": ori, "canal_mid": mid, "length": LENGTH, "mesial_sign": MS, "scale": s, "step": STEP,
      "origin": lo.tolist(), "cej_rule": f"z = 0 at {CROWN_H} mm below the highest cusp",
      "source": "Melbourne Dental School micro-CT (Bruker Skyscan), CC BY 4.0",
      "naming": "MB root = buccal root with two canals in its mid third; MB1 buccal, MB2 palatal"}
np.savez_compressed(os.path.join(OUT, "u26.npz"), tooth=tooth, pulp=pul, crown_pts=crown_pts, origin=lo, step=STEP,
                    T=T, FT=FT, Pp=Pp, FP=FP)
np.savez_compressed(os.path.join(OUT, "u26_sdf.npz"), tooth=St.astype(np.float32), pulp=Sp.astype(np.float32))
json.dump(lm, open(os.path.join(OUT, "u26.json"), "w"), indent=1)
print(json.dumps({k: lm[k] for k in ("mesial_sign", "orifice", "apex", "canal_mid")}, indent=0))
