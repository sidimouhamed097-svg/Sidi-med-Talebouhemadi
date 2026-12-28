"""ENDODONTİ KLİNİK ATLASI · book · tissue model for any prepared micro-CT specimen (prep_single.py output: spec.npz,
spec_sdf.npz, spec.json). Same colours, materials and tissue codes as tissue3.Tooth26 (the approved v3 look); only the
layer geometry is set per tooth type from mean values (Wheeler's Dental Anatomy; enamel thickness from the literature
means used in the captions):

  type       CEJ curve on the proximal faces   enamel: cervical → axial → incisal edge / cusp
  incisor    3.0 mm (maxillary central ≈ 3.5)   0 → 1.0 mm (2 mm above the CEJ) → +0.6 mm near the edge
  canine     2.5 mm                             0 → 0.9 mm → +0.8 mm at the cusp
  premolar   1.0 mm                             0 → 1.2 mm → +1.0 mm at the cusps
  molar      0.9 mm (tissue3 default)           0 → 1.3 mm → +1.0 mm at the cusps

The CEJ is z = 0 on the labial/buccal and lingual faces and rises by `curve` toward the mesial and distal faces
(x = ±rx, half the cervical MD width, measured on the specimen).
"""
import json
import os

import numpy as np
from scipy import ndimage as nd

from tissue3 import Tooth26, smoothstep

TYPES = {"incisor": (3.0, 1.0, 0.6), "canine": (2.5, 0.9, 0.8), "premolar": (1.0, 1.2, 1.0), "molar": (0.9, 1.3, 1.0)}


class Specimen(Tooth26):
    def __init__(self, directory, kind, clean=0):
        """clean: radius (voxels) of a morphological opening of the pulp space (removes segmentation spikes in a
        noisy crown); the pulp SDF is then rebuilt from the opened mask"""
        d = np.load(os.path.join(directory, "spec.npz"))
        sd = np.load(os.path.join(directory, "spec_sdf.npz"))
        self.lm = json.load(open(os.path.join(directory, "spec.json")))
        self.o, self.st = d["origin"], float(d["step"])
        self.tooth, self.pulp = d["tooth"], d["pulp"]
        self.St, self.Sp = nd.gaussian_filter(sd["tooth"], 1.0), nd.gaussian_filter(sd["pulp"], 1.0)
        self.shape = self.St.shape
        self.xs, self.ys, self.zs = [self.o[k] + self.st * np.arange(self.shape[k]) for k in range(3)]
        if clean:
            r = int(clean)
            ball = np.sum(np.mgrid[-r:r + 1, -r:r + 1, -r:r + 1] ** 2, 0) <= r * r
            pm = nd.binary_opening(self.pulp, ball)
            lab, n = nd.label(pm)
            if n > 1:
                pm = lab == (np.argmax(nd.sum(pm, lab, range(1, n + 1))) + 1)
            self.tooth = self.tooth | (self.pulp & ~pm)
            self.pulp = pm
            sp = (nd.distance_transform_edt(~pm) - nd.distance_transform_edt(pm)) * self.st
            self.Sp = nd.gaussian_filter(sp.astype(np.float32), 1.2)
        # DEJ reference: the outer SDF lightly smoothed (0.6 mm, as for the molar, thins the enamel of slender
        # anterior crowns to nothing, so 0.25 mm here)
        self.Ss = nd.gaussian_filter(self.St, 0.25 / self.st)
        self.top = float(self.zs[np.nonzero(self.tooth.any((0, 1)))[0].max()])
        k0 = int(round((0.0 - self.o[2]) / self.st))
        ii = np.nonzero(self.tooth[:, :, k0].any(1))[0]
        self.rx = 0.5 * self.st * (ii.max() - ii.min())
        self.xc = float(self.o[0] + self.st * (ii.max() + ii.min()) / 2)
        self.curve, self.ax_en, self.tip_en = TYPES[kind]
        self.kind = kind
        self.MS = 1
        cl = np.array(self.lm["centerline"])
        self.CL = cl
        # anatomical apex = root tip: lowest tooth voxels (spec.json "apex" is the canal end, not the root tip)
        kz = np.nonzero(self.tooth.any((0, 1)))[0].min()
        ii, jj = np.nonzero(self.tooth[:, :, kz + 1] | self.tooth[:, :, kz])
        self.anat_apex = np.array([self.o[0] + self.st * ii.mean(), self.o[1] + self.st * jj.mean(), self.o[2] + self.st * kz])
        self.AP = {"C": self.anat_apex}
        ori = np.array(self.lm["orifice"])
        if ori[2] < -3.0:  # radius rule failed on a narrow chamber: canal entrance at the cervical level
            ori = cl[int(np.argmin(np.abs(cl[:, 2] + 1.0)))]
        self.ORI = {"C": ori}
        self.lm["orifice"] = ori.tolist()
        self.MID = {"C": cl[len(cl) // 2]}
        self.chamber_c = np.array(self.lm["chamber"])

    def cej(self, x):
        return self.curve * np.clip(((x - self.xc) / self.rx) ** 2, 0, 1)

    def _thick(self, h, z):
        return self.ax_en * smoothstep(0, 2.0, h) + self.tip_en * smoothstep(self.top - 3.0, self.top - 0.3, z)

    def enamel_thick(self, p):
        return self._thick(p[:, 2] - self.cej(p[:, 0]), p[:, 2])

    def cem_thick(self, p):
        return 0.05 + 0.2 * np.clip((self.cej(p[:, 0]) - p[:, 2]) / 13.0, 0, 1) ** 1.3

    def enamel_sdf(self):
        X, Y, Z = np.meshgrid(self.xs, self.ys, self.zs, indexing="ij", sparse=True)
        h = Z - self.cej(X)
        return np.maximum(np.maximum(self.St, -(self.Ss + self._thick(h, Z))), -h).astype(np.float32)
