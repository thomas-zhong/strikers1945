#!/usr/bin/env python3
"""Synthesize crisp retro arcade SFX WAV files using pure Python stdlib (zero external assets)."""
import math
import os
import random
import struct
import wave

OUT_DIR = "strikers1945-godot/assets/sfx"
os.makedirs(OUT_DIR, exist_ok=True)
SR = 22050

def save_wav(name, samples):
    path = os.path.join(OUT_DIR, name)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        raw = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            raw.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(raw))

# 1. Player crisp laser/vulcan shot (0.06s descending square blip)
n = int(SR * 0.06)
save_wav("shot.wav", [
    (1.0 if math.sin(2*math.pi*(1200 - 800*(i/n))*(i/SR)) >= 0 else -1.0) * 0.22 * (1.0 - i/n)
    for i in range(n)
])

# 2. Small explosion (0.28s filtered noise burst + low punch)
rng = random.Random(1945)
n = int(SR * 0.28)
lp = 0.0
sm = []
for i in range(n):
    t = i / n
    lp = lp * 0.78 + rng.uniform(-1.0, 1.0) * 0.22
    punch = math.sin(2*math.pi*(140 - 95*t)*(i/SR)) * 0.45
    sm.append((lp * 1.4 + punch) * 0.45 * ((1.0 - t) ** 1.3))
save_wav("exp_small.wav", sm)

# 3. Large Boss / bomber explosion (0.65s deep rumble + crackle)
n = int(SR * 0.65)
lp = 0.0
lg = []
for i in range(n):
    t = i / n
    lp = lp * 0.86 + rng.uniform(-1.0, 1.0) * 0.14
    sub = math.sin(2*math.pi*(90 - 55*t)*(i/SR)) * 0.55
    lg.append((lp * 1.8 + sub) * 0.55 * ((1.0 - t) ** 1.1))
save_wav("exp_large.wav", lg)

# 4. Gold Bar 2000 / Power-Up chime (0.22s bright arcade arpeggio C6-E6-G6-C7)
n = int(SR * 0.22)
freqs = [1046.5, 1318.5, 1568.0, 2093.0]
chime = []
for i in range(n):
    t = i / n
    f = freqs[min(3, int(t * 4))]
    env = (1.0 - (t * 4 % 1.0) * 0.4) * (1.0 - t * 0.5)
    chime.append(math.sin(2*math.pi*f*(i/SR)) * 0.30 * env)
save_wav("pickup.wav", chime)

# 5. Charge Shot / B-29 Bomb unleash (0.45s rising turbine + roar)
n = int(SR * 0.45)
lp = 0.0
bomb = []
for i in range(n):
    t = i / n
    lp = lp * 0.82 + rng.uniform(-1.0, 1.0) * 0.18
    sw = math.sin(2*math.pi*(220 + 620*t)*(i/SR)) * 0.35
    bomb.append((lp * 1.5 + sw) * 0.50 * (1.0 - t * 0.6))
save_wav("bomb.wav", bomb)

print("Synthesized 5 retro arcade SFX WAVs in", OUT_DIR)
