"""v3 step 3/3: split the micro-CT volume into hard tissue and pulp. outside = flood from the corner; pulp = the
space the closed tooth envelope encloses that is not hard tissue. python mel_pulp.py <vox.npz> <out.npz> <closing: 5>"""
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
