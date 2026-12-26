"""v3 step 3/3: split the micro-CT volume into hard tissue and pulp. outside = flood from the corner; pulp = the
space the closed tooth envelope encloses that is not hard tissue. python mel_pulp.py <vox.npz> <out.npz> <closing: 5> [--slices]
--interior: the scan surface holds a closed pulp-space surface, so the pulp is an enclosed interior region (every
interior component except the largest, the hard tissue, of at least 2000 voxels).
--slices: for a pulp that stays open to the outside through a wide foramen (an immature or resorbed apex), also take,
slice by slice across the long axis, the outside space that the tooth's cross-section encloses."""
import sys, numpy as np
from scipy import ndimage as nd
d = np.load(sys.argv[1]); lab = d["lab"]; surf = d["surf"]; comps = d["comps"]; g = float(d["step"])
outside = lab == lab[0, 0, 0]
solid = ~outside
del lab
r = int(sys.argv[3])
cl = nd.binary_closing(np.pad(solid, r + 2), nd.generate_binary_structure(3, 1), iterations=r)[r + 2:-r - 2, r + 2:-r - 2, r + 2:-r - 2]
env = nd.binary_fill_holes(cl)
cand = env & outside
if "--slices" in sys.argv:
    ax = int(np.argmax(solid.shape))
    sl = np.zeros_like(solid)
    for k in range(solid.shape[ax]):
        idx = [slice(None)] * 3; idx[ax] = k; idx = tuple(idx)
        sl[idx] = nd.binary_fill_holes(cl[idx])
    cand |= sl & outside
if "--interior" in sys.argv:
    lab0 = d["lab"]
    for sz, ci in comps[1:]:
        if sz >= 2000:
            cand |= lab0 == ci
    solid &= ~cand
    del lab0
l, n = nd.label(cand); s = np.bincount(l.ravel()); s[0] = 0
main = s.argmax()
# keep the main pulp and any piece ≥ 40 voxels lying ≥ 6 voxels deep inside the envelope (canal fragments, not grooves)
depth = nd.distance_transform_edt(env)
keep = np.zeros(len(s), bool); keep[main] = True
mx = nd.maximum(depth, l, index=np.arange(len(s)))
keep |= (s >= 40) & (np.asarray(mx) >= 8)
keep[0] = False
pulp = keep[l]
print("closing", r, "main", s[main], "kept pieces", int(keep.sum()), "pulp voxels", int(pulp.sum()), "vol model^3", pulp.sum() * g ** 3)
np.savez_compressed(sys.argv[2], solid=solid & ~pulp, pulp=pulp, origin=d["origin"], step=g)
