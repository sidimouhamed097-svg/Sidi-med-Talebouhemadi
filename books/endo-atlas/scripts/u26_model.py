"""
Endodontic Atlas · the prepared maxillary first molar (u26.npz from prep_u26.py) and its landmarks.

Frame (mm): +Z occlusal, CEJ at z = 0, -Y buccal, +Y palatal, mesial = mesial_sign · X.
Tissue volumes: tooth (outer solid), pulp (pulp space), enamel (outer crown layer, graded thickness).
"""
import json
import os

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree


class U26:
    def __init__(self, directory):
        d = np.load(os.path.join(directory, "u26.npz"))
        lm = json.load(open(os.path.join(directory, "u26.json")))
        self.lm = lm
        self.T, self.FT, self.Pp, self.FP = d["T"], d["FT"], d["Pp"], d["FP"]
        self.tooth, self.pulp = d["tooth"], d["pulp"]
        self.origin, self.step = d["origin"], float(d["step"])
        self.crown_pts = d["crown_pts"]
        self.MS = lm["mesial_sign"]
        self.AP = {k: np.array(v) for k, v in lm["apex"].items()}
        self.shape = self.tooth.shape
        ax = [self.origin[k] + self.step * np.arange(self.shape[k]) for k in range(3)]
        self.xs, self.ys, self.zs = ax
        self._landmarks()

    # ------------------------------------------------------------------ landmarks
    def _landmarks(self):
        pulp, zs, step = self.pulp, self.zs, self.step
        ncomp = [nd.label(pulp[:, :, k])[1] if pulp[:, :, k].any() else 0 for k in range(pulp.shape[2])]
        area = pulp.sum((0, 1)) * step * step
        kmax = int(np.argmax(area))
        k = kmax
        while k > 0 and ncomp[k - 1] <= 1:
            k -= 1
        self.Z_FLOOR = float(zs[k])
        self.Z_ROOF = float(zs[np.nonzero(area > 0.5 * area.max())[0].max()])
        self.Z_TOP = float(self.T[:, 2].max())
        Pp = self.Pp
        sel = Pp[(Pp[:, 2] < self.Z_FLOOR - 0.2) & (Pp[:, 2] > self.Z_FLOOR - 1.2)]
        self.ORI = {}
        for nm, a in self.AP.items():
            dxy = np.linalg.norm(sel[:, :2] - (0.65 * a[:2] + 0.35 * sel[:, :2].mean(0)), axis=1)
            self.ORI[nm] = sel[np.argmin(dxy)]
        if "orifice" in self.lm:  # canal-traced orifices from relabel_u26.py
            self.ORI = {k: np.array(v) for k, v in self.lm["orifice"].items()}
        ch = Pp[Pp[:, 2] > self.Z_FLOOR + 0.5]
        self.horns = {}
        for nm, sx, sy in (("MB", self.MS, -1), ("DB", -self.MS, -1), ("MP", self.MS, 1), ("DP", -self.MS, 1)):
            s = ch[(np.sign(ch[:, 0]) == sx) & (np.sign(ch[:, 1]) == sy)]
            if len(s):
                self.horns[nm] = s[np.argmax(s[:, 2])]
        # chamber footprint (xy mask) between floor and roof
        kz = (zs > self.Z_FLOOR) & (zs < self.Z_ROOF + 1.5)
        self.chamber_xy = pulp[:, :, kz].any(2)

    def canal_mid(self, nm, f=0.5):
        o, a = self.ORI[nm], self.AP[nm]
        q = o + (a - o) * f
        return self.Pp[np.argmin(np.linalg.norm(self.Pp - q, axis=1))]

    # ------------------------------------------------------------------ tissues
    def enamel(self):
        """outer layer of the crown: ≈0.4 mm at the CEJ to ≈2.2 mm at the cusps"""
        if hasattr(self, "_enamel"):
            return self._enamel
        depth = nd.distance_transform_edt(self.tooth) * self.step
        X, Y, Z = np.meshgrid(self.xs, self.ys, self.zs, indexing="ij")
        thick = 0.35 + 1.85 * np.clip(Z / max(self.Z_TOP - 1.0, 1e-3), 0, 1) ** 1.3
        cand = self.tooth & (depth < thick) & (Z > -0.3)
        # only where the nearest outer surface is white (crown) on the model's own colour map
        idx = np.argwhere(cand)
        pts = self.origin + idx * self.step
        dc, _ = cKDTree(self.crown_pts).query(pts)
        da, _ = cKDTree(self.T).query(pts)
        keep = dc < da + 0.25
        en = np.zeros(self.shape, bool)
        en[tuple(idx[keep].T)] = True
        self._enamel = en
        self._depth = depth
        return en

    def _hull_sd(self):
        from scipy.spatial import ConvexHull

        P = np.array([self.ORI[k][:2] for k in self.ORI])
        hull = P[ConvexHull(P).vertices]
        X, Y = np.meshgrid(self.xs, self.ys, indexing="ij")
        pts = np.stack([X.ravel(), Y.ravel()], 1)
        dmin = np.full(len(pts), np.inf)
        _a, _b = hull[1] - hull[0], hull[2] - hull[1]
        sgn = np.sign(_a[0] * _b[1] - _a[1] * _b[0])
        inside = np.ones(len(pts), bool)
        for i in range(len(hull)):
            a, b = hull[i], hull[(i + 1) % len(hull)]
            e = b - a
            t = np.clip(((pts - a) @ e) / (e @ e), 0, 1)
            dmin = np.minimum(dmin, np.linalg.norm(pts - (a + t[:, None] * e), axis=1))
            inside &= sgn * (e[0] * (pts[:, 1] - a[1]) - e[1] * (pts[:, 0] - a[0])) >= 0
        return np.where(inside, -dmin, dmin).reshape(X.shape)

    def outline_sd(self):
        """2D signed distances of the access outline at the floor (orifice hull) and at the roof
        (orifice hull ∪ the chamber's full footprint: no overhanging roof remnants)"""
        h = self._hull_sd()
        kz = (self.zs > self.Z_FLOOR + 0.4) & (self.zs < self.Z_ROOF + 0.1)
        ch = self.pulp[:, :, kz].any(2)
        dc = np.where(ch, -nd.distance_transform_edt(ch), nd.distance_transform_edt(~ch)) * self.step
        self._sd_floor = h - 0.25
        self._sd = np.minimum(h - 0.35, dc + 0.05)
        return self._sd

    def cutter_sdf(self, wall_deg=5.0):
        """3D SDF of the access cutter: funnel-shaped walls from the orifices (floor) to the outline at the
        roof, then slightly divergent toward the occlusal surface"""
        if not hasattr(self, "_sd"):
            self.outline_sd()
        Z = self.zs[None, None, :]
        t = np.clip((Z - self.Z_FLOOR) / (self.Z_ROOF - self.Z_FLOOR), 0, 1)
        s2 = self._sd_floor[:, :, None] * (1 - t) + self._sd[:, :, None] * t
        s2 = s2 - np.tan(np.radians(wall_deg)) * np.clip(Z - self.Z_ROOF, 0, None)
        # never below the pulp chamber floor: local floor height of the chamber, roof level outside it
        kz = (self.zs > self.Z_FLOOR - 1.5) & (self.zs < self.Z_ROOF + 0.5)
        sub = self.pulp[:, :, kz]
        has = sub.any(2)
        first = np.argmax(sub, axis=2)
        hf = np.where(has, self.zs[kz][first], self.Z_ROOF - 0.2)
        hf = nd.grey_erosion(hf, size=3)
        self._hf = hf
        return np.maximum(s2, (hf[:, :, None] + 0.05) - Z).astype(np.float32)

    def outline_xy(self, z=None):
        """the access outline at height z as a polyline (for dashed overlays)"""
        from skimage.measure import find_contours

        z = self.Z_TOP - 1.0 if z is None else z
        r = np.tan(np.radians(5.0)) * max(z - self.Z_ROOF, 0)
        cs = find_contours(self._sd, r)
        c = max(cs, key=len)
        return np.stack([self.origin[0] + c[:, 0] * self.step, self.origin[1] + c[:, 1] * self.step], 1)
