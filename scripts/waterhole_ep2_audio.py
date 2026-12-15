"""Soundtrack for The Waterhole, episode 2 "The Itch": synthesised music and
cartoon sound effects, timed to animations/waterhole_ep2.py.  numpy only.

    python scripts/waterhole_ep2_audio.py   ->  output/audio/waterhole_ep2.wav

Reuses the instruments and sound helpers from episode 1's soundtrack.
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
                                 pluck, put, slide, squeak, sweep, thump, tt)

DUR = 36.0
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- sounds

def buzz(d, f=210.0):
    """A fly: buzzy saw wave with a wandering pitch and loudness."""
    t = tt(d)
    wob = 1 + 0.06 * np.sin(2 * np.pi * 3.1 * t) + 0.03 * np.sin(2 * np.pi * 7.3 * t + 1)
    ph = np.cumsum(f * wob) / SR
    saw = 2 * (ph % 1.0) - 1
    s = band(saw, 150, 4000) * 0.22
    loud = 0.55 + 0.45 * np.sin(2 * np.pi * 0.7 * t) ** 2
    fade = np.minimum(t / 0.15, 1) * np.minimum((d - t) / 0.15, 1)
    return s * loud * fade


def scratch(d, rate):
    """Rough rubbing: bursts of filtered noise at `rate` strokes per second."""
    t = tt(d)
    s = band(noise(d), 700, 5000)
    strokes = np.abs(np.sin(np.pi * rate * t)) ** 3
    return s * strokes * np.minimum(t / 0.1, 1) * np.minimum((d - t) / 0.2, 1) * 0.3


def creak(d, f0=90, f1=160):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = np.cumsum(f) / SR
    pulses = (np.sin(2 * np.pi * ph) > 0.92).astype(float)
    s = band(pulses + 0.2 * noise(d), 200, 2500)
    return s * np.minimum(t / 0.1, 1) * np.minimum((d - t) / 0.1, 1) * 0.35


def whoosh(d=0.35, lo=300, hi=2500):
    t = tt(d)
    s = band(noise(d), lo, hi)
    return s * np.sin(np.pi * t / d) ** 2 * 0.5


def stream(d):
    """Water squirted from a hippo's mouth."""
    t = tt(d)
    s = band(noise(d), 900, 6000) * (0.8 + 0.2 * np.sin(2 * np.pi * 31 * t))
    return s * np.minimum(t / 0.03, 1) * np.minimum((d - t) / 0.06, 1) * 0.4


def splat():
    d = 0.35
    return (band(noise(d), 200, 3000) * env(d, 0.001, 0.07) * 0.7
            + sweep(300, 90, d) * env(d, 0.001, 0.05) * 0.4)


def snort():
    d = 0.4
    return band(noise(d), 120, 900) * env(d, 0.02, 0.1) * 0.9


def trumpet(f0, f1, d):
    """Elephant trumpet: a brassy saw sweep."""
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
    ph = np.cumsum(f) / SR
    saw = sum(np.sin(2 * np.pi * k * ph) / k for k in range(1, 9))
    s = band(saw, 150, 5000)
    return s * np.minimum(t / 0.04, 1) * np.minimum((d - t) / 0.15, 1) * 0.35


def inhale(d):
    t = tt(d)
    s = band(noise(d), 600, 3000)
    return s * (t / d) ** 1.5 * 0.35


def twinkle(f):
    d = 0.35
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.01 * f * t)) * env(d, 0.002, 0.08) * 0.18


def chuckle():
    return blip(240, 180, 0.1, 0.45)


def pop():
    return blip(500, 1500, 0.07, 0.5)


# ----------------------------------------------------------------- music

def music(t0, t1, bpm, melody, bass, gain=1.0):
    beat = 60 / bpm
    step = beat / 2
    i = 0
    t = t0
    while t < t1 - 0.05:
        m = melody[i % len(melody)]
        if m is not None:
            put(pluck(note(m), 0.4, 0.15), t, gain, 0.25)
        if i % 2 == 0:
            b = bass[(i // 2) % len(bass)]
            if b is not None:
                put(pluck(note(b), 0.55, 0.22, 0.1), t, gain, -0.2)
        if i % 2 == 1:
            put(band(noise(0.05), 5000, 11000) * env(0.05, 0.002, 0.012) * 0.08,
                t, gain, 0.4)
        i += 1
        t += step


# G major, sneaky and bouncy (a different tune from episode 1)
MEL_A = [67, None, 71, None, 74, 72, 71, None, 69, None, 71, 72, 74, None, None, None,
         67, None, 71, None, 76, 74, 72, None, 71, 69, 67, 69, 71, None, None, None]
BASS_A = [43, 50, 43, 50, 40, 47, 45, 50]
# relaxed groove for the scratching
MEL_B = [74, None, 76, 74, 71, None, 67, None, 69, 71, None, 74, 76, None, None, None]
BASS_B = [43, 47, 48, 50, 43, 47, 45, 50]
# happy reprise
MEL_C = [79, 76, 74, 76, 79, None, 83, None, 81, 79, 76, 79, 74, None, None, None]


def main():
    from animations import waterhole_ep2 as E

    put(B.wind(DUR), 0, 1.0)
    for _ in range(12):
        tb = rng.uniform(0.3, 12)
        for k in range(rng.integers(1, 4)):
            put(B.chirp_bird(), tb + k * 0.14, 0.6, rng.uniform(-0.8, 0.8))

    # --- music bed
    music(0.0, 16.3, 112, MEL_A, BASS_A, 0.8)
    music(21.9, 27.6, 96, MEL_B, BASS_B, 0.75)
    music(30.8, 34.1, 120, MEL_C, BASS_A, 0.75)

    # --- the fly
    put(buzz(E.T_FLY_LAND - 1.0), 1.0, 1.0, 0.3)
    put(blip(2500, 2500, 0.03, 0.3), E.T_FLY_LAND, 1, 0.0)       # tick: lands
    put(slide(500, 300, 0.4, 30), 3.85, 0.6, 0.0)                 # shiver
    put(buzz(E.T_FLY_BACK - 12.8, 230), 12.8, 0.7, -0.2)
    put(buzz(E.T_FLY_TRUNK - 24.9, 220), 24.9, 0.8, 0.2)
    put(slide(1200, 300, 0.2), E.T_FLY_TRUNK - 0.05, 0.7, 0.2)    # sucked up the trunk
    put(buzz(1.2, 260), E.T_ACHOO, 0.8, -0.3)                      # blown out, tumbling
    put(buzz(34.2 - 33.2, 210), 33.2, 0.9, 0.0)
    put(blip(2500, 2500, 0.03, 0.3), E.T_FLY_LEG, 1, 0.0)

    # --- spinning after the fly (hooves scrambling)
    k = 0
    while 4.9 + k * 0.11 < 7.5:
        put(clop(), 4.9 + k * 0.11, 0.6, -0.4 + 0.8 * ((k % 4) / 3))
        k += 1
    put(slide(400, 900, 1.3), 5.0, 0.35, 0.0)
    put(slide(900, 400, 1.3), 6.3, 0.35, 0.0)

    # --- kicking at her own neck
    for tk in (8.8, 9.2, 9.6):
        put(whoosh(0.3), tk - 0.15, 0.9, -0.2)
        put(boing(240, 0.3), tk + 0.05, 0.4, -0.2)

    # --- turn and walk to the tree
    for k in range(9):
        put(clop(), 10.7 + k * 0.22, 0.7, -0.5)

    # --- rubbing against the acacia
    put(scratch(E.T_RUB[1] - E.T_RUB[0], 4.4), E.T_RUB[0], 1.2, -0.3)
    put(slide(500, 330, 1.2, 4) * 0.6, 13.5, 0.5, -0.3)            # "ahhh"
    put(creak(2.0, 80, 200), 14.4, 0.8, -0.4)
    put(creak(0.6, 200, 320), 15.8, 1.0, -0.4)                     # bending far
    # SNAP: the tree twangs back and flings her
    put(boing(110, 1.2), E.T_SNAP, 1.6, -0.3)
    put(whoosh(0.8, 200, 3000), E.T_SNAP + 0.05, 1.2, 0.0)
    put(slide(700, 1500, 0.9) * 0.8, E.T_SNAP + 0.1, 0.6, 0.2)     # yelp in flight
    put(thump(1.2), E.T_FLING_END, 1.1, 0.0)
    put(band(noise(0.7), 200, 2000) * env(0.7, 0.01, 0.2) * 0.35, E.T_FLING_END, 1, 0)
    for k in range(10):                                            # leaves rustle
        put(band(noise(0.15), 2000, 7000) * env(0.15, 0.01, 0.05) * 0.2,
            E.T_SNAP + 0.2 + k * 0.17, 1, -0.5)

    # --- the hippo helps (badly)
    for k in range(6):
        put(blip(rng.uniform(250, 600), rng.uniform(700, 1100), 0.06, 0.35),
            19.0 + k * 0.07, 1, 0.3)                               # bubbles as he rises
    put(blip(200, 260, 0.2, 0.5), 19.5, 1, 0.3)                    # inhale
    put(stream(E.T_SQUIRT[1] - E.T_SQUIRT[0] + 0.1), E.T_SQUIRT[0], 1.3, 0.0)
    put(splat(), 20.3, 1.2, -0.2)
    for k in range(4):
        put(blip(1300, 700, 0.06, 0.3), 20.7 + k * 0.28, 1, -0.2)  # drip
    put(blip(1700, 1700, 0.05, 0.3), 21.0, 1, -0.2)                # blink

    # --- the elephant wakes and lumbers over
    put(snort(), E.T_WAKE, 1.0, 0.4)
    put(trumpet(300, 420, 0.4), E.T_WAKE + 0.35, 0.6, 0.4)
    t = E.T_EWALK[0] + 0.2
    while t < E.T_EWALK[1]:
        put(thump(1.4), t, 0.7, 0.3)
        t += 1 / 2.8

    # --- the scratch: trunk rubs, her leg thumps like a happy dog
    put(scratch(E.T_SCRATCH[1] - E.T_SCRATCH[0], 5.0), E.T_SCRATCH[0], 1.0, 0.0)
    t = 25.7
    while t < E.T_SCRATCH[1] - 0.05:
        put(thump(0.6), t, 0.45, -0.2)
        t += 1 / 5.2
    put(slide(420, 300, 1.6, 5) * 0.6, 25.5, 0.5, -0.1)            # "ohhh yes"
    for k, n in enumerate((74, 79, 83)):
        put(pluck(note(n), 0.8, 0.18, 0.1), 25.6 + k * 0.1, 1.0, 0)

    # --- ah... ah... ACHOO
    for k, ta in enumerate((27.75, 28.35, 28.95)):
        put(inhale(0.45 + 0.1 * k), ta - 0.1, 0.8 + 0.2 * k, 0.2)
        put(slide(300 + 80 * k, 420 + 120 * k, 0.35), ta, 0.35, 0.2)
    roll_d = E.T_ACHOO - 28.0                                      # drum roll
    t = 28.0
    while t < E.T_ACHOO - 0.02:
        put(band(noise(0.04), 200, 2500) * env(0.04, 0.001, 0.01) * 0.25,
            t, 0.5 + 0.8 * (t - 28.0) / roll_d, 0.0)
        t += 0.045
    d = 1.2
    put(band(noise(d), 150, 7000) * env(d, 0.004, 0.25), E.T_ACHOO, 1.6, 0.0)
    put(trumpet(430, 250, 0.9), E.T_ACHOO, 1.3, 0.0)
    put(thump(1.6), E.T_ACHOO, 0.9, 0.0)
    put(slide(1000, 300, 0.6) * 0.8, E.T_ACHOO + 0.1, 0.5, -0.3)    # she's blown over
    put(thump(1.1), E.T_SIT, 1.1, -0.3)
    put(band(noise(0.8), 200, 2000) * env(0.8, 0.01, 0.25) * 0.35, E.T_SIT, 1, -0.3)

    # --- dizzy stars, hippo laughs
    t = E.T_SIT + 0.2
    k = 0
    while t < 32.1:
        put(twinkle(note(84 + (0, 4, 7, 12)[k % 4])), t, 1, 0.3 * ((-1) ** k))
        t += 0.16
        k += 1
    for k in range(10):
        put(chuckle(), 30.8 + k * 0.2, 1, 0.3)

    # --- the fly lands again... uh-oh
    put(pop(), 34.45, 1.0, 0.0)                                    # her eyes snap open
    put(pluck(note(67), 1.2, 0.22, 0.2), 34.9, 1.6, 0)
    put(pluck(note(66), 1.6, 0.22, 0.2), 35.25, 1.6, 0)
    put(pluck(note(54), 1.6, 0.2, 0.1), 35.25, 1.6, 0)

    out = B.mix[: int(SR * DUR)]
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.6 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "waterhole_ep2.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
