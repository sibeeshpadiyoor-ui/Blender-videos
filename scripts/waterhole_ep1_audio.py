"""Soundtrack for The Waterhole, episode 1: synthesised music and cartoon
sound effects, timed to the animation.  numpy only.

    python scripts/waterhole_ep1_audio.py   ->  output/audio/waterhole_ep1.wav
"""
import math
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SR = 44100
DUR = 36.0
rng = np.random.default_rng(3)
mix = np.zeros((int(SR * DUR) + SR, 2))


def put(sig, t, gain=1.0, pan=0.0):
    """Add a mono signal at time t (s); pan -1 left .. 1 right."""
    i = int(t * SR)
    sig = sig[: max(len(mix) - i, 0)]
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    mix[i:i + len(sig), 0] += sig * gain * l * 1.41
    mix[i:i + len(sig), 1] += sig * gain * r * 1.41


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(d, a=0.005, r=None):
    t = tt(d)
    e = np.minimum(t / a, 1.0) if a > 0 else np.ones_like(t)
    if r:
        e *= np.exp(-t / r)
    return e


def sweep(f0, f1, d, shape="exp"):
    t = tt(d)
    if shape == "exp":
        f = f0 * (f1 / f0) ** (t / d)
    else:
        f = f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def band(sig, lo, hi):
    spec = np.fft.rfft(sig)
    fr = np.fft.rfftfreq(len(sig), 1 / SR)
    spec[(fr < lo) | (fr > hi)] = 0
    return np.fft.irfft(spec, len(sig))


def noise(d):
    return rng.standard_normal(int(d * SR))


# ---------------------------------------------------------------- sounds

def thump(big=1.0):
    d = 0.5 * big
    body = sweep(95 * big ** -0.3, 38, d) * env(d, 0.002, 0.12 * big)
    dirt = band(noise(d), 60, 900) * env(d, 0.001, 0.05) * 0.5
    return (body + dirt) * 0.9


def clop():
    d = 0.12
    return (sweep(420, 260, d) * env(d, 0.001, 0.025) * 0.6
            + band(noise(d), 800, 3500) * env(d, 0.0005, 0.012) * 0.25)


def slide(f0, f1, d, vib=6.0):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d) * (1 + 0.015 * np.sin(2 * np.pi * vib * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    s += 0.25 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return s * env(d, 0.02) * np.minimum((d - t) / 0.03, 1.0) * 0.35


def boing(f=180, d=0.45):
    t = tt(d)
    freq = f * (1 + 0.6 * np.exp(-t / 0.05)) * (1 + 0.12 * np.sin(2 * np.pi * 14 * t)
                                                * np.exp(-t / 0.25))
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * env(d, 0.002, 0.18) * 0.5


def squeak(f=1400, d=0.12):
    return slide(f, f * 1.35, d, 22) * 0.6


def blip(f0, f1, d=0.09, g=0.5):
    return sweep(f0, f1, d) * env(d, 0.002, d / 3) * g


def slurp(d):
    t = tt(d)
    n = noise(d)
    out = np.zeros_like(t)
    # a gurgling band of noise wobbling up and down
    for k in range(int(d * 14)):
        a, b = int(k / 14 * SR), int((k + 1) / 14 * SR)
        c = 300 + 500 * abs(math.sin(k * 1.7)) + 200 * (k % 3)
        out[a:b] = band(n[a:b], c * 0.7, c * 1.4)
    out *= 0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)
    for k in range(int(d * 11)):        # bubbles
        tb = rng.uniform(0, d - 0.1)
        f = rng.uniform(250, 700)
        i = int(tb * SR)
        bub = blip(f, f * 1.8, 0.06, 0.4)
        out[i:i + len(bub)] += bub
    return out * np.minimum(t / 0.1, 1) * np.minimum((d - t) / 0.2, 1) * 0.5


def shower(d):
    t = tt(d)
    s = band(noise(d), 1500, 9000) * 0.18
    s *= np.minimum(t / 0.3, 1) * np.minimum((d - t) / 0.5, 1)
    for k in range(int(d * 18)):        # big splats in the patter
        tb = rng.uniform(0, d - 0.1)
        i = int(tb * SR)
        sp = band(noise(0.08), 400, 4000) * env(0.08, 0.001, 0.02) * 0.35
        s[i:i + len(sp)] += sp
    return s


def cricket():
    d = 0.5
    t = tt(d)
    gate = (np.sin(2 * np.pi * 30 * t) > 0.3) * (t < 0.25)
    return np.sin(2 * np.pi * 4300 * t) * gate * 0.12


def chirp_bird():
    f = rng.uniform(2400, 3600)
    d = rng.uniform(0.06, 0.12)
    return slide(f, f * rng.uniform(1.2, 1.6), d, 30) * 0.35


def wind(d):
    t = tt(d)
    w = band(noise(d), 80, 500)
    w *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t + 1)
    return w * 0.05


# ----------------------------------------------------------------- music

def pluck(f, d=0.5, g=0.18, bright=0.35):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + bright * np.sin(4 * np.pi * f * t) \
        * np.exp(-t / 0.08) + 0.15 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.04)
    return s * env(d, 0.003, d / 4) * g


def note(n):
    return 440 * 2 ** ((n - 69) / 12)


def music(t0, t1, bpm, melody, bass, gain=1.0, pan=0.2):
    beat = 60 / bpm
    step = beat / 2
    i = 0
    t = t0
    while t < t1 - 0.05:
        m = melody[i % len(melody)]
        if m is not None:
            put(pluck(note(m), 0.45, 0.16), t, gain, pan)
        if i % 2 == 0:
            b = bass[(i // 2) % len(bass)]
            if b is not None:
                put(pluck(note(b), 0.6, 0.22, 0.1), t, gain, -0.2)
        if i % 2 == 1:      # soft shaker on the off-beat
            put(band(noise(0.06), 5000, 11000) * env(0.06, 0.002, 0.015) * 0.08,
                t, gain, 0.4)
        i += 1
        t += step


# C major pentatonic, bouncy
MEL_A = [72, None, 76, 79, 76, None, 74, 72, 69, None, 72, 74, 76, None, None, None,
         72, None, 76, 79, 81, 79, 76, None, 74, 76, 74, 72, 74, None, None, None]
BASS_A = [48, 55, 48, 55, 45, 52, 47, 55]
MEL_B = [79, 81, 79, 76, 79, 81, 84, None, 81, 79, 76, 79, 81, None, 76, 79]
BASS_B = [48, 55, 50, 57, 53, 60, 55, 50]


def main():
    from animations import waterhole_ep1 as W

    put(wind(DUR), 0, 1.0)
    for _ in range(14):
        tb = rng.uniform(0.3, 16)
        for k in range(rng.integers(1, 4)):
            put(chirp_bird(), tb + k * 0.14, 0.6, rng.uniform(-0.8, 0.8))

    music(0.0, 16.85, 104, MEL_A, BASS_A, 0.9)

    # giraffe pacing in: hooves
    f = W.G_FREQ
    k = 1
    while k / (2 * f) < 5.9:
        tb = k / (2 * f)
        if tb > 2.1:
            put(clop(), tb, 0.8, -0.6)
            put(clop(), tb + 0.07, 0.5, -0.6)
        k += 1
    put(blip(500, 900, 0.12, 0.35), 6.2, 1, -0.4)          # lick
    put(blip(800, 500, 0.12, 0.35), 6.7, 1, -0.4)
    put(slide(300, 420, 2.0), 7.2, 0.5, -0.3)              # neck bends down
    put(squeak(1100, 0.9) * np.sin(np.linspace(0, 60, int(0.9 * SR))) ** 2,
        9.4, 0.7, -0.3)                                    # straining
    put(slide(600, 700, 0.7), 10.6, 0.4, -0.4)             # first spread
    for ts in (12.06, 13.1, 14.08):                        # slips
        put(slide(900, 420, 0.14), ts - 0.04, 0.9, -0.4)
        put(boing(200, 0.4), ts + 0.06, 0.7, -0.4)
    put(slide(350, 1300, 1.8), 14.5, 0.55, -0.2)           # tongue stretches
    put(slide(1300, 1340, 0.6, 10), 16.3, 0.3, -0.2)       # ...quivers

    for ts in W.stomp_times():                             # STOMP
        put(thump(1.3), ts, 1.0, 0.5)
    put(slide(90, 60, 3.0, 2) * 0.8, 17.0, 0.6, 0.3)       # tension drone
    put(slide(700, 400, 0.25), 19.6, 0.4, 0.3)             # trunk dips
    put(slurp(2.6), 20.2, 3.0, 0.2)                        # SLURP
    put(blip(300, 120, 0.25, 0.6), 22.8, 1.0, 0.0)         # gulp
    put(band(noise(0.25), 150, 900) * env(0.25, 0.01, 0.07) * 0.5,
        22.95, 1.0, 0.0)                                   # squelch in mud
    put(blip(1800, 1800, 0.05, 0.3), 22.95, 1, 0)          # blink
    for k in range(3):                                     # awkward silence
        put(cricket(), 23.95 + k * 0.42, 1.0, 0.6)
    put(slide(300, 1100, 1.0), 25.2, 0.45, 0.3)            # trunk up
    music(26.0, 31.0, 140, MEL_B, BASS_B, 0.8)
    put(band(noise(0.5), 300, 3000) * env(0.5, 0.01, 0.15) * 0.8,
        26.3, 1.0, 0.2)                                    # PSHHH
    put(shower(3.2), 26.35, 1.8, 0.0)
    put(blip(400, 1200, 0.12, 0.4), 29.95, 1.0, 0.3)       # the last drop
    put(slide(1200, 900, 1.0, 3) * 0.5, 30.0, 0.5, 0.0)    # ...flying
    put(blip(1600, 2400, 0.08, 0.6), 31.0, 1.0, -0.3)      # plink
    put(blip(260, 110, 0.2, 0.7), 31.15, 1.0, -0.3)        # gulp
    for k, n in enumerate((79, 84, 88)):                   # bliss chime
        put(pluck(note(n), 0.9, 0.2, 0.1), 31.3 + k * 0.1, 1.0, 0)
    put(slide(800, 200, 0.2), 32.25, 0.9, -0.3)            # legs give way
    put(thump(1.0), 32.45, 1.2, -0.3)
    put(band(noise(0.8), 200, 2000) * env(0.8, 0.01, 0.25) * 0.35,
        32.47, 1.0, -0.3)                                  # dust
    put(boing(150, 0.6), 32.6, 0.5, -0.3)
    for k in range(5):                                     # hippo chuckles
        put(blip(220, 170, 0.11, 0.45), 32.75 + k * 0.17, 1, 0.1)
    for k, n in enumerate((60, 64, 67, 72)):               # title sting
        put(pluck(note(n), 2.5, 0.2, 0.2), 33.0 + k * 0.08, 2.2, 0.0)
        put(pluck(note(n - 12), 2.5, 0.15, 0.1), 33.0 + k * 0.08, 2.2, 0.0)

    out = mix[: int(SR * DUR)]
    # gentle compression: level by a high percentile, then soft-clip peaks
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.8 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "waterhole_ep1.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
