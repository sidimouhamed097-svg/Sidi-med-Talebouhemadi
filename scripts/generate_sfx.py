"""Generate the episode's subtle sound effects procedurally (original, royalty-free).

Usage: python scripts/generate_sfx.py public/sfx
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)
out = sys.argv[1] if len(sys.argv) > 1 else "public/sfx"
os.makedirs(out, exist_ok=True)


def t(d):
    return np.arange(int(SR * d)) / SR


def env(n, a, r, shape=2.0):
    e = np.ones(n)
    na, nr = int(SR * a), int(SR * r)
    if na:
        e[:na] = np.linspace(0, 1, na) ** shape
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** shape
    return e


def lowpass(x, cutoff):
    # one-pole low-pass, cutoff may be an array (sweeps)
    cutoff = np.broadcast_to(cutoff, x.shape)
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def save(name, x, peak_db=-12.0):
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (peak_db / 20)
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(os.path.join(out, name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# Whoosh: band-limited noise swelling and sweeping up then down
d = 0.7
n = rng.standard_normal(len(t(d)))
sweep = 300 + 2600 * np.sin(np.linspace(0, np.pi, len(n))) ** 2
save("whoosh.wav", highpass(lowpass(n, sweep), 120) * env(len(n), 0.35, 0.33, 1.6))

# Drill: high-speed handpiece whine (harmonics + slight wobble) with airy noise
d = 1.4
tt = t(d)
f = 5200 + 120 * np.sin(2 * np.pi * 7 * tt)
ph = 2 * np.pi * np.cumsum(f) / SR
x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3.01 * ph)
x += 0.25 * highpass(rng.standard_normal(len(tt)), 3000)
save("drill.wav", x * env(len(tt), 0.12, 0.35, 1.5), -14)

# Tick: soft UI pop for labels
d = 0.09
tt = t(d)
x = np.sin(2 * np.pi * (1800 - 9000 * tt) * tt) * np.exp(-tt * 55)
save("tick.wav", x, -14)

# Impact: deep soft sub hit
d = 1.2
tt = t(d)
f = 90 * np.exp(-tt * 2.2) + 38
x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2)
x += 0.2 * lowpass(rng.standard_normal(len(tt)), 400) * np.exp(-tt * 9)
save("impact.wav", x * env(len(tt), 0.005, 0.2), -10)

# Scrape: excavator grains (short filtered noise bursts)
d = 1.1
tt = t(d)
nz = highpass(lowpass(rng.standard_normal(len(tt)), 3500), 900)
grains = np.zeros(len(tt))
for s in np.linspace(0.02, 0.95, 7):
    i = int(s * SR)
    L = int(0.09 * SR)
    grains[i : i + L] += np.hanning(L) * (0.6 + 0.4 * rng.random())
save("scrape.wav", nz * grains, -16)

# Rewind: reversed whoosh with rising pitch flutter
d = 0.8
tt = t(d)
nz = rng.standard_normal(len(tt))
x = lowpass(nz, 500 + 4000 * (tt / d) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * (8 + 30 * tt) * tt))
save("rewind.wav", highpass(x, 150) * env(len(tt), 0.1, 0.15), -14)

# Cure: two soft beeps of a curing light
d = 0.6
tt = t(d)
x = np.zeros(len(tt))
for s in (0.0, 0.3):
    i = int(s * SR)
    L = int(0.16 * SR)
    seg = np.arange(L) / SR
    x[i : i + L] += np.sin(2 * np.pi * 1320 * seg) * env(L, 0.01, 0.06, 1.0)
save("cure.wav", x, -16)

# Fill: soft creamy swell for the restoration flowing in
d = 1.3
tt = t(d)
x = lowpass(rng.standard_normal(len(tt)), 700) + 0.3 * np.sin(2 * np.pi * 220 * tt) * np.sin(np.pi * tt / d)
save("fill.wav", x * env(len(tt), 0.5, 0.6, 1.5), -16)

# Chime: elegant end-card bell chord
d = 2.2
tt = t(d)
x = np.zeros(len(tt))
for fr, a in ((523.25, 1.0), (659.25, 0.7), (783.99, 0.55), (1046.5, 0.35)):
    x += a * (np.sin(2 * np.pi * fr * tt) + 0.2 * np.sin(2 * np.pi * fr * 2.76 * tt)) * np.exp(-tt * (2.2 + fr / 900))
save("chime.wav", x * env(len(tt), 0.004, 0.3), -12)

# Warning: low pulsing tone for the danger moment
d = 1.6
tt = t(d)
x = np.sin(2 * np.pi * 110 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * tt - np.pi / 2)) ** 2
x += 0.3 * np.sin(2 * np.pi * 220 * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 2.5 * tt - np.pi / 2)) ** 2
save("warning.wav", x * env(len(tt), 0.05, 0.3), -14)
print("ok", sorted(os.listdir(out)))
