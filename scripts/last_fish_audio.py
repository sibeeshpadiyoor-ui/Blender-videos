"""Soundtrack for Wondoodle's "The Last Fish": synthesised music and cartoon
sound effects, timed to the beats in animations/last_fish.py.  numpy only.

    python scripts/last_fish_audio.py   ->  output/audio/last_fish.wav

Reuses the instruments and sound helpers from the Waterhole soundtracks.
"""
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import waterhole_ep1_audio as B  # noqa: E402
from waterhole_ep1_audio import (SR, band, blip, boing, clop, env, note, noise,  # noqa: E402
                                 pluck, put, slide, squeak, thump, tt)
from waterhole_ep2_audio import music, splat, whoosh  # noqa: E402

DUR = 36.0
rng = np.random.default_rng(31)


# ---------------------------------------------------------------- sounds

def sea(d):
    """Gentle waves lapping at the ice."""
    t = tt(d)
    s = band(noise(d), 80, 900)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * t) ** 2
    return s * swell * 0.05


def squawk(d=0.45, f=950.0):
    """Gull cry: a harsh, sliding buzz."""
    t = tt(d)
    fr = f * (1 + 0.35 * np.sin(np.pi * t / d)) * (1 + 0.03 * np.sin(2 * np.pi * 30 * t))
    ph = np.cumsum(fr) / SR
    saw = 2 * (ph % 1.0) - 1
    s = band(saw + 0.3 * noise(d), 500, 6000)
    return s * np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.08, 1) * 0.18


def flaps(d, rate):
    """Wing beats: soft whooshes at `rate` per second."""
    t = tt(d)
    s = band(noise(d), 150, 1500)
    beats = np.abs(np.sin(np.pi * rate * t)) ** 4
    return s * beats * 0.22


def snore(d=2.6):
    t = tt(d)
    half = d * 0.5
    inhale = band(noise(d), 300, 1500) * np.where(t < half, (t / half) ** 2, 0) * 0.25
    ph = 2 * np.pi * 62 * t
    rumble = band(np.sign(np.sin(ph)) * (1 + 0.5 * noise(d) * 0.1), 50, 600)
    out = np.where(t >= half, np.sin(np.pi * (t - half) / half), 0)
    return inhale + rumble * out * 0.22


def growl(d=0.8):
    t = tt(d)
    f = 75 + 8 * np.sin(2 * np.pi * 5 * t)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    s = band(saw * (0.7 + 0.3 * np.sin(2 * np.pi * 23 * t)), 50, 1200)
    return s * np.sin(np.pi * t / d) * 0.45


def burp(d=0.75):
    t = tt(d)
    f = 105 * (68 / 105) ** (t / d)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 27 * t)
    s = band(saw * trem + 0.25 * noise(d), 50, 1800)
    return s * np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.12, 1) * 0.6


def big_splash(d=1.6):
    t = tt(d)
    s = band(noise(d), 120, 7000) * env(d, 0.004, 0.45)
    fizz = band(noise(d), 3000, 9000) * np.exp(-t / 0.9) * 0.15
    return (s + fizz) * 0.7


def little_splash():
    d = 0.3
    return band(noise(d), 400, 6000) * env(d, 0.002, 0.07) * 0.35


def bubbles(n, t0, span, gain=0.8, pan=0.0):
    for _ in range(n):
        put(blip(rng.uniform(300, 700), rng.uniform(800, 1500), 0.05, 0.3),
            t0 + rng.uniform(0, span), gain, pan)


def crunch():
    d = 0.18
    return band(noise(d), 1500, 8000) * env(d, 0.002, 0.04) * 0.3


def ding(f=1760):
    d = 1.2
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.76 * f * t)) * env(d, 0.002, 0.35) * 0.12


def chuckle():
    return blip(900, 650, 0.09, 0.35)


# ----------------------------------------------------------------- music

# F major, plucky and pleased with itself
MEL_A = [65, None, 69, 72, 74, 72, 69, None, 67, None, 70, 69, 67, None, None, None,
         65, None, 69, 72, 77, 76, 74, None, 72, 70, 69, 67, 65, None, None, None]
BASS_A = [41, 48, 41, 48, 46, 53, 48, 43]
# tug-of-war: a see-sawing tease
MEL_T = [72, 71, 72, 71, 72, None, 74, None, 72, 71, 72, 71, 69, None, 67, None]
BASS_T = [41, 41, 43, 43, 46, 46, 48, 48]
# reprise after the burp
MEL_C = [77, None, 74, 72, 74, None, 69, None, 72, 70, 69, 67, 65, None, None, None]


def main():
    from animations import last_fish as L

    put(B.wind(DUR), 0, 0.8)
    put(sea(DUR), 0, 1.0, 0.1)
    for tb in (1.6, 4.9):                          # far-off gulls
        put(squawk(0.3, 1300), tb, 0.25, 0.7)

    # --- music: bouncy until the crash, a tease for the tug, a reprise
    music(0.0, L.T_GRAB, 116, MEL_A, BASS_A, 0.8)
    music(L.T_GRAB, L.T_CRASH - 0.1, 132, MEL_T, BASS_T, 0.7)
    music(L.T_STARE - 0.1, 35.6, 116, MEL_C, BASS_A, 0.55)

    # --- Bruno snores through it all
    t = 0.6
    while t < L.T_CRASH - 1.0:
        put(snore(), t, 0.7, 0.4)
        t += 3.0

    # --- fishing: foot taps, a bloop, the leap, SNAP
    for k in range(7):
        put(clop() * 0.6, 1.0 + k * 0.25, 0.5, -0.3)
    bubbles(4, 2.5, 0.6, 0.6, -0.3)
    put(little_splash(), L.T_LEAP, 1.0, -0.3)
    put(slide(500, 1300, L.T_CATCH - L.T_LEAP), L.T_LEAP, 0.35, -0.3)
    put(blip(2600, 1800, 0.04, 0.6), L.T_CATCH, 1.0, -0.3)       # snap
    put(blip(600, 1400, 0.12, 0.4), L.T_CATCH + 0.15, 1.0, -0.3)  # "!"

    # --- showing off
    for th in (5.8, 6.5, 7.2):
        put(boing(320, 0.3), th, 0.5, 0.0)
        put(crunch(), th + 0.3, 0.8, 0.0)
    put(flaps(1.8, 6.0), 5.75, 0.6, 0.0)
    for k, n in enumerate((65, 69, 72, 77)):
        put(pluck(note(n), 0.7, 0.18, 0.3), 6.0 + k * 0.09, 1.0, 0.1)

    # --- here comes the gull
    put(squawk(0.5), 7.85, 1.0, -0.6)
    put(whoosh(1.0, 300, 3000), L.T_SWOOP - 0.3, 1.0, -0.4)
    put(blip(2400, 1600, 0.04, 0.6), L.T_GRAB, 1.0, -0.2)         # grab
    put(flaps(L.T_LAUNCH - L.T_GRAB, 5.5), L.T_GRAB, 0.5, -0.1)

    # --- the tug of war
    t = L.T_GRAB + 0.2
    k = 0
    while t < 17.5:
        put(squeak(rng.uniform(900, 1500), 0.1), t, 0.45, 0.3 * ((-1) ** k))
        t += 1 / 2.2
        k += 1
    for tg in (9.6, 11.1, 15.8, 17.0):
        put(squawk(0.35, rng.uniform(850, 1050)), tg, 0.6, -0.2)
    put(slide(400, 1000, 0.6) * 0.8, 10.2, 0.35, 0.2)               # Pip strains
    put(whoosh(L.T_SPIN[1] - L.T_SPIN[0], 200, 2500), L.T_SPIN[0], 1.2, 0.0)
    put(slide(600, 1400, 1.0), L.T_SPIN[0] + 0.4, 0.3, 0.3)

    # --- BOING into Bruno, silence, an eye opens
    put(boing(140, 0.9), L.T_CRASH, 1.4, 0.2)
    put(thump(1.4), L.T_CRASH, 0.8, 0.2)
    put(blip(1700, 1700, 0.05, 0.3), L.T_WAKE, 1.0, 0.3)            # eye opens
    put(blip(420, 250, 0.16, 0.5), 19.95, 1.0, -0.2)                # gulp (nervous)
    put(growl(0.9), 20.15, 1.2, 0.3)
    for k in range(5):                                               # tiptoe away
        put(pluck(note(84 - 2 * k), 0.15, 0.1, 0.2), L.T_BACKOFF[0] + k * 0.16, 1.0, -0.3)

    # --- he turns, heaves himself up and FLOPS
    for th in (21.1, 21.5, 21.95, 22.3):
        put(thump(1.6), th + 0.27, 0.9, 0.3)
    put(slide(160, 320, 0.6, 3), 22.2, 0.6, 0.3)                    # heave
    put(whoosh(0.7, 150, 2000), L.T_FLOP, 1.1, 0.2)
    put(big_splash(), L.T_HIT, 1.0, 0.2)
    put(thump(1.8), L.T_HIT, 1.2, 0.2)
    put(whoosh(0.5, 400, 5000), L.T_LAUNCH - 0.2, 1.2, -0.1)        # the wave
    put(slide(700, 1700, 1.4), L.T_LAUNCH + 0.05, 0.4, -0.3)        # Pip: "wheee"
    put(squawk(0.7, 1100), L.T_LAUNCH + 0.1, 0.9, 0.3)
    t = L.T_HIT + 0.5
    while t < 25.6:                                                  # spray patters down
        put(little_splash() * 0.4, t, 0.5, rng.uniform(-0.6, 0.6))
        t += rng.uniform(0.08, 0.2)
    bubbles(8, L.T_SURFACE[1] - 0.4, 0.6, 0.7, 0.3)
    put(thump(1.0), L.T_PIP_LAND, 1.0, -0.2)
    put(crunch(), L.T_PIP_LAND, 1.0, -0.2)
    put(thump(0.7), L.T_GULL_LAND, 0.8, 0.3)
    put(crunch(), L.T_GULL_LAND, 0.8, 0.3)

    # --- the fish falls from the sky... GULP
    put(slide(1900, 500, L.T_GULP - 27.2, 0) * 0.9, 27.2, 0.6, 0.2)
    put(blip(260, 90, 0.3, 0.8), L.T_GULP + 0.05, 1.3, 0.2)
    put(splat() * 0.5, L.T_GULP + 0.05, 0.8, 0.2)
    for k, n in enumerate((72, 76, 79)):                             # smug "mmm"
        put(pluck(note(n), 0.9, 0.12, 0.1), 29.2 + k * 0.15, 1.0, 0.2)

    # --- hic... BURP, and SPLAT on Pip's head
    put(blip(300, 500, 0.08, 0.4), 30.9, 1.0, 0.2)
    put(burp(), L.T_BURP, 1.8, 0.2)
    put(whoosh(0.8, 500, 4000), L.T_BURP + 0.1, 0.8, 0.0)
    put(splat(), L.T_ON_HEAD, 1.3, -0.2)
    put(boing(500, 0.35), L.T_ON_HEAD + 0.02, 0.4, -0.2)
    k = 0
    while 32.2 + k * 0.19 < 35.2:                                    # laughs as long as he does
        put(chuckle(), 32.2 + k * 0.19, 1.0 - 0.4 * (k * 0.19 / 3.0), 0.4)
        k += 1
    put(ding(), L.T_STARE, 1.0, 0.0)

    out = B.mix[: int(SR * DUR)]
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.6 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "last_fish.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
