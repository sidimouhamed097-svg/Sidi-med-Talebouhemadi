"""Prepare the Dt Sidi outro portrait: background removal + gentle, natural clean-up.

Free and local: rembg with the BiRefNet-portrait model (open weights) and pymatting.
The face is never reshaped or retouched; only edge colours, a touch of contrast and
light sharpening are applied, plus soft fades where the photo frame cuts the body.

Usage: pip install rembg onnxruntime pymatting
       python scripts/prepare_portrait.py photo.png public/brand/dt-sidi-portrait.png [x0 y0 x1 y1]
"""
import sys

import numpy as np
from PIL import Image, ImageFilter
from pymatting import estimate_foreground_ml
from rembg import new_session, remove

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
if len(sys.argv) == 7:
    im = im.crop(tuple(int(v) for v in sys.argv[3:7]))

mask = remove(im, session=new_session("birefnet-portrait"), only_mask=True)
c = np.asarray(im).astype(np.float64) / 255
a = np.asarray(mask.convert("L")).astype(np.float64) / 255

# colour decontamination: remove the old background's tint from hair/edge pixels
x = np.clip(estimate_foreground_ml(c, a), 0, 1)
lum = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
x = x + 0.06 * np.clip(0.35 - lum, 0, None)  # lift the deepest shadows slightly
x = 0.5 + (x - 0.5) * 1.05  # +5 % contrast
g = x.mean(2, keepdims=True)
x = np.clip(g + (x - g) * 1.04, 0, 1)  # +4 % saturation
img = Image.fromarray((x * 255 + 0.5).astype("uint8")).filter(ImageFilter.UnsharpMask(radius=2.2, percent=45, threshold=2))

h, w = a.shape
yy, xx = np.mgrid[0:h, 0:w]


def ss(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


alpha = a * ss((h - yy) / 360) * ss(np.minimum(xx, w - 1 - xx) / 120)
Image.fromarray(np.dstack([np.asarray(img), (alpha * 255 + 0.5).astype("uint8")]), "RGBA").save(dst, optimize=True)
print("saved", dst, img.size)
