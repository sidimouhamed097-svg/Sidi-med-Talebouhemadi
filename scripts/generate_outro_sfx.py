"""Generate the Dt Sidi outro sound (original, procedural): a soft airy swell that
blooms into a low warm pulse and a gentle golden shimmer. No music.

Usage: python scripts/generate_outro_sfx.py public/sfx/outro.wav
"""
import sys
import wave

import numpy as np

SR = 48000
D = 3.0
rng = np.random.default_rng(11)
n = int(SR * D)
t = np.arange(n) / SR


def onepole(x, cut):
    cut = np.broadcast_to(cut, x.shape)
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a[i]) * x[i] + a[i] * acc
        y[i] = acc
    return y


HIT = 0.62  # bloom point (s), when the name appears

# 1. airy swell: band-limited noise rising into the bloom, then fading
noise = rng.standard_normal(n)
sweep = 250 + 3200 * np.clip(t / HIT, 0, 1) ** 2
air = onepole(noise, sweep) - onepole(noise, 180)
air_env = np.where(t < HIT, (t / HIT) ** 2.5, np.exp(-(t - HIT) / 0.35))
air *= air_env * 0.5

# 2. warm low pulse at the bloom
tt = np.clip(t - HIT, 0, None)
on = (t >= HIT).astype(float)
low = np.sin(2 * np.pi * 62 * tt) * np.exp(-tt / 0.55) * (1 - np.exp(-tt / 0.008)) * on * 0.55

# 3. golden shimmer: soft bell partials, slightly detuned, slow decay
shimmer = np.zeros(n)
for f, amp, dec in [(1046.5, 0.32, 1.4), (1568.0, 0.22, 1.1), (2093.0, 0.14, 0.9), (2637.0, 0.08, 0.7), (3136.0, 0.05, 0.55)]:
    for det in (-0.6, 0.6):
        shimmer += amp * np.sin(2 * np.pi * (f + det) * tt) * np.exp(-tt / dec)
shimmer *= (1 - np.exp(-tt / 0.012)) * on * 0.5

dry = air + low + shimmer

# simple stereo room: a few feedback-free taps with damping
def room(x, taps):
    y = x.copy()
    for d, g in taps:
        k = int(SR * d)
        y[k:] += g * onepole(x, 3500)[: n - k]
    return y

L = room(dry, [(0.031, 0.32), (0.067, 0.24), (0.113, 0.17), (0.181, 0.11), (0.29, 0.07)])
R = room(dry, [(0.037, 0.31), (0.074, 0.23), (0.121, 0.16), (0.193, 0.10), (0.31, 0.06)])
st = np.stack([L, R], 1)
fade = np.ones(n)
fade[-int(SR * 0.4):] = np.linspace(1, 0, int(SR * 0.4)) ** 2
st *= fade[:, None]
st *= 10 ** (-12 / 20) / np.abs(st).max()

with wave.open(sys.argv[1] if len(sys.argv) > 1 else "public/sfx/outro.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok")
