"""Simulated periapical radiographs (digitally reconstructed radiographs, DRR) from the licensed 3D models.

A parallel-beam projection of linear attenuation through tissue volumes (Beer–Lambert), then a digital
sensor look: log exposure, gamma, quantum noise and a slight unsharpness. Every DRR is labelled on the page
as «Simülasyon radyografi (3B modelden hesaplanmıştır)»; it is never presented as a patient radiograph.

Relative attenuation (≈ 60–70 kVp; enamel ≈ 1.8 × dentin; steel ≫ tissue):
  enamel 1.0 · dentin/cementum 0.55 · pulp/soft tissue 0.12 · stainless steel / NiTi 9.0
"""
import numpy as np
from scipy import ndimage as nd

MU = {"enamel": 1.0, "dentin": 0.55, "soft": 0.12, "steel": 9.0}


def mu_volume(dentin, enamel=None, pulp=None, metal=None):
    mu = np.where(dentin, MU["dentin"], 0.0).astype(np.float32)
    if enamel is not None:
        mu = np.where(enamel & dentin, MU["enamel"], mu)
    if pulp is not None:
        mu = np.where(pulp, MU["soft"], mu)
    if metal is not None:
        mu = np.where(metal, MU["steel"], mu)
    return mu


def project(mu, step, view_deg=0.0, axis=1):
    """line integrals (mm) along `axis` after turning the volume `view_deg` about z (horizontal angulation:
    + = tube shifted mesially for a buccal-object-rule view). Returns image [z, x] with z up."""
    v = mu
    if view_deg:
        v = nd.rotate(mu, view_deg, axes=(0, 1), reshape=True, order=1, mode="constant")
    img = v.sum(axis=axis) * step  # (x, z)
    return img.T[::-1]  # rows = z from top (occlusal up)


def sensor(L, px_per_mm, step, gain=0.22, gamma=1.6, noise=0.018, blur_mm=0.035, seed=3, flip_vertical=False,
           pad_mm=2.5):
    """attenuation path image → 8-bit radiograph (bright = radiopaque), resampled to px_per_mm"""
    z = px_per_mm * step
    L = np.clip(nd.zoom(L, z, order=3), 0, None)
    pad = int(pad_mm * px_per_mm)
    L = np.pad(L, pad)
    I = 1 - np.exp(-gain * L)  # absorbed fraction
    I = I ** gamma
    I = nd.gaussian_filter(I, blur_mm * px_per_mm)
    I = I + 0.9 * (I - nd.gaussian_filter(I, 1.2 * px_per_mm))  # sensor software sharpening (unsharp mask)
    I = I + 0.9 * (I - nd.gaussian_filter(I, 0.35 * px_per_mm))  # fine-detail enhancement (canals, PDL-scale edges)
    rng = np.random.default_rng(seed)
    I = I + rng.normal(0, noise, I.shape) * (0.6 + 0.4 * (1 - I))
    I = 0.07 + 0.88 * np.clip(I, 0, 1)  # base + fog of the sensor
    if flip_vertical:
        I = I[::-1]
    return (np.clip(I, 0, 1) * 255).astype(np.uint8)


def frame(img8, radius_px=40):
    """intraoral sensor outline: rounded corners outside become page white later (alpha mask)"""
    h, w = img8.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = radius_px
    cx = np.clip(xx, r, w - 1 - r)
    cy = np.clip(yy, r, h - 1 - r)
    inside = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    return np.dstack([img8, img8, img8, np.where(inside, 255, 0).astype(np.uint8)])


def enamel_shell(tooth, step, z_cej_index, z_top_index):
    """enamel cap: thickness 0 at the CEJ → ≈2.2 mm at the cusps (no hard band at the CEJ)"""
    depth = nd.distance_transform_edt(tooth) * step
    k = np.arange(tooth.shape[2])
    t = np.clip((k - z_cej_index) / max(z_top_index - z_cej_index, 1), 0, 1)
    thick = 2.2 * t ** 0.8
    return tooth & (depth < thick[None, None, :])
