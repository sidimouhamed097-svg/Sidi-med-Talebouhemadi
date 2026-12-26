"""Episode 02 sound effects: original and procedural (numpy), so they are royalty-free.

Writes public/sfx/ep02/*.wav (48 kHz mono). Existing SFX are not touched.
Usage: python scripts/generate_sfx_ep02.py public/sfx/ep02
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(202)
out = sys.argv[1] if len(sys.argv) > 1 else "public/sfx/ep02"
os.makedirs(out, exist_ok=True)


def tt(d):
    return np.arange(int(SR * d)) / SR


def onepole(x, cut):
    cut = np.broadcast_to(cut, x.shape)
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def save(name, x, peak_db=-12.0):
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (peak_db / 20)
    fade = min(len(x), int(SR * 0.02))
    x[-fade:] *= np.linspace(1, 0, fade)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def thump(t, f0, f1, dec):
    f = f1 + (f0 - f1) * np.exp(-t / 0.03)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t / dec) * (1 - np.exp(-t / 0.002))


# heartbeat: lub-dub
t = tt(0.7)
hb = thump(t, 90, 48, 0.09)
d = int(SR * 0.17)
hb[d:] += 0.7 * thump(t[: len(t) - d], 80, 44, 0.08)
save("heartbeat.wav", onepole(hb, 600), -10)

# throb: the pain pulse, a dull pressure swell
t = tt(0.6)
th = thump(t, 70, 38, 0.16) + 0.25 * onepole(rng.standard_normal(len(t)), 300) * np.exp(-t / 0.12)
save("throb.wav", th, -11)

# release: an airy exhale as the pain vanishes
t = tt(1.4)
n = rng.standard_normal(len(t))
env = np.sin(np.pi * np.clip(t / 1.4, 0, 1)) ** 2
save("release.wav", onepole(n, 900 + 1200 * (1 - t / 1.4)) * env, -16)

# timelapse: rising shimmer whoosh
t = tt(1.0)
n = rng.standard_normal(len(t))
sweep = 300 + 5000 * (t / 1.0) ** 2
w = (onepole(n, sweep) - onepole(n, 200)) * np.sin(np.pi * t / 1.0) ** 1.5
w += 0.15 * np.sin(2 * np.pi * (600 + 900 * t) * t) * np.sin(np.pi * t / 1.0)
save("timelapse.wav", w, -13)

# birds: soft morning chirps
t = tt(3.0)
b = np.zeros(len(t))
for start in [0.1, 0.35, 0.5, 1.2, 1.38, 2.1, 2.3, 2.45]:
    i0 = int(start * SR)
    dur = int(0.09 * SR)
    tc = np.arange(dur) / SR
    f = 3200 + 1400 * np.sin(2 * np.pi * 18 * tc) + rng.uniform(-300, 300)
    ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tc / tc[-1])
    b[i0 : i0 + dur] += ch * rng.uniform(0.5, 1)
save("birds.wav", b, -18)

# scan: x-ray sweep
t = tt(1.2)
n = rng.standard_normal(len(t))
sc = (onepole(n, 2500) - onepole(n, 900)) * np.sin(np.pi * t / 1.2)
sc += 0.3 * np.sin(2 * np.pi * 220 * t) * np.sin(np.pi * t / 1.2) * (1 + 0.5 * np.sin(2 * np.pi * 9 * t))
save("scan.wav", sc, -14)

# zap: a tiny nerve spark
t = tt(0.18)
z = (rng.standard_normal(len(t)) * 0.6 + np.sin(2 * np.pi * 1800 * t)) * np.exp(-t / 0.03)
save("zap.wav", z - onepole(z, 600), -16)

# beep: monitor
t = tt(0.16)
save("beep.wav", np.sin(2 * np.pi * 1046 * t) * np.minimum(1, t / 0.005) * np.exp(-t / 0.09), -16)

# flatline: a soft, held monitor tone
t = tt(1.4)
fl = np.sin(2 * np.pi * 1046 * t) * np.minimum(1, t / 0.01) * np.minimum(1, (1.4 - t) / 0.4)
save("flatline.wav", fl, -18)

# uv: dark reveal swell
t = tt(1.3)
uv = thump(t, 110, 55, 0.5) * 0.8 + 0.3 * onepole(rng.standard_normal(len(t)), 1200) * np.exp(-t / 0.4)
uv += 0.2 * np.sin(2 * np.pi * 523 * t) * np.exp(-t / 0.6) * (1 - np.exp(-t / 0.05))
save("uv.wav", uv, -12)

# ooze: slow bubbly spread
t = tt(1.5)
oz = np.zeros(len(t))
for start in np.linspace(0.05, 1.3, 9):
    i0 = int(start * SR)
    dur = int(0.12 * SR)
    tc = np.arange(dur) / SR
    f = rng.uniform(160, 320) * (1 + 1.5 * tc / tc[-1])
    oz[i0 : i0 + dur] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tc / tc[-1]) * rng.uniform(0.4, 1)
save("ooze.wav", onepole(oz, 900), -15)

# rumble: deep inflammation
t = tt(1.6)
rb = onepole(rng.standard_normal(len(t)), 120) * np.sin(np.pi * t / 1.6) * 3 + 0.4 * np.sin(2 * np.pi * 42 * t) * np.sin(np.pi * t / 1.6)
save("rumble.wav", rb, -11)

# message: deep hit + air
t = tt(1.8)
m = thump(t, 120, 40, 0.45) + 0.25 * onepole(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.25)
save("message.wav", m, -10)

# tap: phone touch
t = tt(0.12)
save("tap.wav", np.sin(2 * np.pi * 1500 * t) * np.exp(-t / 0.015) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t / 0.006), -16)

# confirm: two soft rising tones
t = tt(0.5)
c = np.zeros(len(t))
for st, f in [(0, 784), (0.12, 1175)]:
    i0 = int(st * SR)
    tc = t[: len(t) - i0]
    c[i0:] += np.sin(2 * np.pi * f * tc) * np.exp(-tc / 0.18) * np.minimum(1, tc / 0.005)
save("confirm.wav", c, -16)
print("ok")
