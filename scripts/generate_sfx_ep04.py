"""Episode 04 sound effects: original and procedural (numpy), royalty-free.

Writes public/sfx/ep04/*.wav (48 kHz mono, peak -12 dBFS). Existing SFX are not touched.
Usage: python scripts/generate_sfx_ep04.py public/sfx/ep04
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(404)
out = sys.argv[1] if len(sys.argv) > 1 else "public/sfx/ep04"
os.makedirs(out, exist_ok=True)


def tt(d):
    return np.arange(int(SR * d)) / SR


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)


def save(name, x, peak_db=-12.0):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    f = min(len(x), int(SR * 0.02))
    x[-f:] *= np.linspace(1, 0, f)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# lightbox: soft click + short fluorescent shimmer
t = tt(0.9)
click = band(rng.normal(size=t.size), 1500, 6000) * np.exp(-t * 90)
hum = (np.sin(2 * np.pi * 120 * t) * 0.3 + np.sin(2 * np.pi * 240 * t) * 0.15) * np.minimum(1, t * 8) * np.exp(-t * 3.5)
shimmer = band(rng.normal(size=t.size), 3000, 9000) * 0.12 * np.minimum(1, t * 10) * np.exp(-t * 4)
save("lightbox.wav", click + hum * 0.35 + shimmer)

# scan: soft rising airy tone (radiograph analysis sweep)
t = tt(1.2)
f = 420 + 380 * t / 1.2
ph = 2 * np.pi * np.cumsum(f) / SR
scan = (np.sin(ph) * 0.5 + np.sin(2 * ph) * 0.15) * np.sin(np.pi * t / 1.2) ** 2
air = band(rng.normal(size=t.size), 2000, 7000) * 0.08 * np.sin(np.pi * t / 1.2)
save("scan.wav", scan + air, -14)

# spray: refrigerant on a cotton pellet (short hiss)
t = tt(0.75)
env = np.minimum(1, t * 30) * np.exp(-np.maximum(0, t - 0.35) * 9)
save("spray.wav", band(rng.normal(size=t.size), 2500, 11000) * env, -14)

# tap: mirror handle on enamel (percussion), two light taps
t = tt(0.6)
x = np.zeros(t.size)
for at in (0.0, 0.26):
    k = (t >= at)
    s = t - at
    x += k * (np.sin(2 * np.pi * 2600 * s) * 0.6 + band(rng.normal(size=t.size), 2000, 8000) * 0.4) * np.exp(-s * 70)
save("tap.wav", x)

# pulse: low, soft heartbeat-like pressure (pain cue), very discreet
t = tt(1.0)
p = np.zeros(t.size)
for at, a in ((0.0, 1.0), (0.22, 0.7)):
    s = np.maximum(0, t - at)
    p += a * np.sin(2 * np.pi * 55 * s) * (t >= at) * np.exp(-s * 18)
save("pulse.wav", p, -14)
print("ok")
