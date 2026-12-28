"""Episode 05 sound effects: original and procedural (numpy), royalty-free.

Writes public/sfx/ep05/*.wav (48 kHz mono, peak -12 dBFS). Existing SFX are not touched.
Usage: python scripts/generate_sfx_ep05.py public/sfx/ep05
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(505)
out = sys.argv[1] if len(sys.argv) > 1 else "public/sfx/ep05"
os.makedirs(out, exist_ok=True)


def tt(d):
    return np.arange(int(SR * d)) / SR


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def save(name, x, peak_db=-12.0):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    f = min(len(x), int(SR * 0.02))
    x[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(out, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# rise: a soft, low organic swell (the molar emerging), 2.8 s
t = tt(2.8)
env = np.sin(np.pi * np.clip(t / 2.8, 0, 1)) ** 1.6
f = 70 + 40 * t / 2.8
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + band(rng.standard_normal(len(t)), 120, 900) * 0.25 * (t / 2.8)
save("rise", x * env)

# flow: viscous liquid glide (sealant), 1.5 s
t = tt(1.5)
n = band(rng.standard_normal(len(t)), 300, 2400)
am = 0.6 + 0.4 * np.sin(2 * np.pi * (5 + 3 * t) * t)
save("flow", n * am * np.sin(np.pi * t / 1.5) ** 1.2)

# glint: a light shimmer (protective layer), 1.2 s
t = tt(1.2)
x = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * (3 + i)) for i, fr in enumerate([1760, 2637, 3520]))
save("glint", x * np.minimum(1, t / 0.01), -14)

# section: a clean slicing swish (anatomical cut), 0.7 s
t = tt(0.7)
n = band(rng.standard_normal(len(t)), 900, 7000)
save("section", n * np.exp(-((t - 0.22) / 0.13) ** 2), -13)
