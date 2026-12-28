"""Ep04: compose an ILLUSTRATIVE periapical-style radiograph from projected tooth thickness.

Usage: python scripts/ep04/radiograph.py <planes.bin> <W> <H> <out.png>
Not a patient image: it is computed from the studio's procedural molar (src/episodes/ep03/tooth3d.ts)
so it lines up with the 3D section in the episode.
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
p = np.fromfile(src, np.float32).reshape(4, H, W)
en, de, pu, mask = p
RES = W / 2.0  # px per model unit (x spans 2 units)
rng = np.random.default_rng(4)

ys = 0.95 - (np.arange(H) + 0.5) / RES  # model y per row
Y = np.repeat(ys[:, None], W, 1)

# --- supporting tissues -------------------------------------------------------
xs = -1.0 + (np.arange(W) + 0.5) / RES
# alveolar crest ~1.5–2 mm below the CEJ, peaking in the interdental septa (between the teeth)
crest_x = -0.24 + 0.11 * np.exp(-(((np.abs(xs) - 0.585) / 0.13) ** 2)) + 0.06 * np.exp(-((xs / 0.12) ** 2))
crest = crest_x[None, :]
bone_region = Y < crest
# distance (px) from the root outline, outside the tooth
dist = ndimage.distance_transform_edt(mask < 0.5)
pdl = (dist > 0) & (dist < 3.2) & bone_region  # radiolucent PDL space
lamina = (dist >= 3.2) & (dist < 7.5) & bone_region  # lamina dura (radiopaque line)

# trabecular bone: band-passed noise
n = rng.normal(size=(H, W))
trab = ndimage.gaussian_filter(n, (3.2, 2.4)) - ndimage.gaussian_filter(n, 10)
trab = (trab - trab.mean()) / trab.std()
bone = np.where(bone_region, 0.5 + 0.065 * trab, 0.0)
bone = np.where(pdl, 0.18, bone)
bone = np.where(lamina, 0.78, bone)
fade_crest = np.clip((crest - Y) / 0.05, 0, 1)
bone *= np.where(bone_region, 0.55 + 0.45 * fade_crest, 0)
# soft tissue (gingiva/cheek) a little above the crest
soft = np.clip((0.22 - Y) / 0.35, 0, 1) * 0.12

# --- attenuation -> film brightness ------------------------------------------
pu = ndimage.gaussian_filter(pu, 1.6)
mu = 3.0 * en + 1.55 * de + 0.1 * pu
mu = np.where(mask > 0.5, mu + 0.25 * np.clip(crest - Y, 0, None) * 0, mu)
dens = 1 - np.exp(-0.95 * mu)
img = np.maximum(dens, 0)
img = np.where(mask > 0.5, img, np.maximum(img, bone * 0.62 + soft))
img = np.where(mask > 0.5, np.maximum(img, 0.15 + 0.0 * bone), img)
# tooth over bone: bone adds behind the root
img = np.where((mask > 0.5) & bone_region, np.clip(img + 0.1 * bone, 0, 1), img)
# local contrast (film latitude): makes canals and chamber read as they do on films
blur = ndimage.gaussian_filter(img, 9)
img = np.clip(img + 0.9 * (img - blur), 0, 1)

# film response, grain, blur, vignette
img = ndimage.gaussian_filter(img, 0.9)
img = np.clip(img, 0, 1) ** 0.85
grain = ndimage.gaussian_filter(rng.normal(size=(H, W)), 0.7) * 0.035
img = img + grain
yy, xx = np.mgrid[0:H, 0:W]
v = 1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2
img = np.clip(img * v + 0.05, 0, 1)

g = (img * 255).astype(np.uint8)
rgb = np.stack([g * 0.97, g * 0.99, g], -1).astype(np.uint8)  # neutral, very slightly cool
im = Image.fromarray(rgb, "RGB").convert("RGBA")
# rounded film corners + embossed dot (orientation mark)
m = Image.new("L", (W, H), 0)
from PIL import ImageDraw
d = ImageDraw.Draw(m)
d.rounded_rectangle([0, 0, W - 1, H - 1], radius=46, fill=255)
im.putalpha(m)
d2 = ImageDraw.Draw(im)
d2.ellipse([W - 62, 30, W - 38, 54], fill=(70, 72, 74, 255))
d2.ellipse([W - 59, 33, W - 41, 51], fill=(40, 42, 44, 255))
im.save(out)
print("saved", out, im.size)
