"""Soundtrack for Wondoodle's "Gnome Alone": synthesised music and cartoon
sound effects, timed to the beats in animations/gnome_alone.py.  numpy only.

    python scripts/gnome_alone_audio.py   ->  output/audio/gnome_alone.wav

Reuses the instruments and sound helpers from the earlier soundtracks.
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
from waterhole_ep2_audio import music, splat, twinkle, whoosh  # noqa: E402

DUR = 36.0
rng = np.random.default_rng(57)


# ---------------------------------------------------------------- sounds

def add(*sigs):
    """Sum signals of different lengths, all starting together."""
    out = np.zeros(max(len(x) for x in sigs))
    for x in sigs:
        out[:len(x)] += x
    return out


def pop_up():
    """Dig pops out of the soil: a cork pop plus a spray of dirt."""
    d = 0.25
    s = band(noise(d), 300, 3500) * env(d, 0.002, 0.06) * 0.35
    p = blip(350, 1100, 0.07, 0.55)
    s[:len(p)] += p
    return s


def duck():
    return slide(900, 260, 0.16, 0) * 0.8


def sniff():
    d = 0.11
    return band(noise(d), 1200, 5000) * env(d, 0.01, 0.04) * 0.35


def lick():
    d = 0.35
    t = tt(d)
    s = band(noise(d), 500, 2500) * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t))
    return s * np.sin(np.pi * t / d) * 0.3


def clang(f=880, big=1.0):
    """Shovel on something hard (or a head)."""
    d = 0.7 * big
    t = tt(d)
    s = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * 2.41 * f * t)
         + 0.35 * np.sin(2 * np.pi * 3.93 * f * t))
    return add(s * env(d, 0.001, 0.12 * big) * 0.22,
               band(noise(0.05), 2000, 8000) * env(0.05, 0.0005, 0.01) * 0.3)


def whack():
    """The shovel slams the soil where Dig was a moment ago."""
    return add(thump(0.8), band(noise(0.2), 150, 2500) * env(0.2, 0.001, 0.05) * 0.5)


def raspberry(d=0.6):
    t = tt(d)
    f = 95 + 25 * np.sin(2 * np.pi * 3 * t)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    flutter = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 31 * t))
    s = band(saw * flutter + 0.3 * noise(d), 80, 3500)
    return s * np.minimum(t / 0.03, 1) * np.minimum((d - t) / 0.08, 1) * 0.45


def tick(f=2200):
    d = 0.05
    return band(noise(d), f * 0.7, f * 1.6) * env(d, 0.0005, 0.008) * 0.4


def shloop(d=0.5):
    """The tomato is sucked under: a falling slurp and a suction pop."""
    t = tt(d)
    f = 700 * (70 / 700) ** (t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5
    s += band(noise(d), 200, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t)) * 0.4
    s *= np.minimum(t / 0.02, 1) * np.minimum((d - t) / 0.06, 1)
    return np.concatenate([s, blip(180, 600, 0.06, 0.6)])


def scrape():
    d = 0.09
    return band(noise(d), 300, 4000) * env(d, 0.003, 0.03) * 0.45


def rustle(d=0.8):
    t = tt(d)
    return band(noise(d), 2000, 8000) * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * 0.18


def crunch():
    d = 0.14
    return band(noise(d), 900, 6000) * env(d, 0.002, 0.03) * 0.3


def ding(f=1568):
    d = 1.2
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.76 * f * t)) * env(d, 0.002, 0.35) * 0.12


def birds(d):
    for _ in range(int(d * 0.9)):
        tb = rng.uniform(0.2, d - 0.5)
        for k in range(rng.integers(2, 4)):
            put(B.chirp_bird(), tb + k * 0.11, 0.35, rng.uniform(-0.8, 0.8))


# ----------------------------------------------------------------- music

# G major, a pottering little march
MEL_A = [67, None, 71, 74, 72, None, 71, 69, 67, None, 69, 71, 72, None, None, None,
         67, None, 71, 74, 76, 74, 72, None, 71, 72, 69, 71, 67, None, None, None]
BASS_A = [43, 50, 43, 50, 48, 55, 50, 45]
# whack-a-mole chase: busy, hopping up and down
MEL_W = [74, 79, 74, 78, 74, 76, 74, 72, 71, 74, 71, 72, 71, 69, 67, None]
BASS_W = [43, 43, 47, 47, 48, 48, 50, 50]
# Dig's tease after the conk
MEL_R = [79, None, 76, 79, 81, None, 79, None]
# frantic digging (minor, low)
MEL_D = [55, 58, 55, 58, 53, 57, 53, 57]
BASS_D = [31, 31, 29, 29]
# Dig's victory on the vine
MEL_V = [79, 81, 83, 86, 83, None, 79, None, 81, 79, 76, 79, 74, None, None, None]


def main():
    from animations import gnome_alone as A

    put(B.wind(DUR), 0, 0.7)
    birds(DUR)

    # --- music
    music(0.0, 6.9, 112, MEL_A, BASS_A, 0.8)
    music(6.9, A.T_SELF_BONK, 140, MEL_W, BASS_W, 0.7)
    music(A.T_RASP - 0.1, A.T_WAIT[0], 150, MEL_R, BASS_W, 0.55)
    music(24.35, A.T_HEAD_OUT - 0.1, 160, MEL_D, BASS_D, 0.45)
    music(A.T_SPROUT + 0.3, A.T_TOSS - 0.1, 124, MEL_V, BASS_A, 0.6)
    for k, n in enumerate((67, 71, 74, 79)):                      # button at the end
        put(pluck(note(n), 0.6, 0.15, 0.3), 35.0 + k * 0.08, 0.8, 0.1)

    # --- polishing: squeak, squeak
    t = 0.45
    while t < A.T_HEAR - 0.2:
        put(squeak(rng.uniform(1700, 2100), 0.09), t, 0.35, 0.25)
        t += 1 / 2.2 / 2
    for k, n in enumerate((79, 83, 86)):                           # pleased hum
        put(pluck(note(n), 0.5, 0.1, 0.1), 1.6 + k * 0.12, 1.0, 0.3)

    # --- Dig's pops, ducks and the misses
    for k, (up, down, hi) in enumerate(A.POPS):
        put(pop_up(), up + 0.08, 0.9, 0.4 * ((-1) ** k))
        put(duck(), down + 0.02, 0.6, 0.4 * ((-1) ** k))
    for tsn in (4.05, 4.3, 4.55, 4.8):
        put(sniff(), tsn, 1.0, 0.3)
    put(lick(), 5.05, 1.0, 0.3)
    put(whoosh(0.4, 300, 2500), A.T_HEAR, 1.0, -0.1)
    put(blip(600, 1500, 0.12, 0.4), A.T_HEAR + 0.35, 0.8, 0.0)      # "!"
    for s in A.STRIKES:
        put(whoosh(0.22, 500, 4000), s - 0.2, 0.9, 0.0)
        put(whack(), s, 1.0, 0.0)

    # --- the tap, the startle, the CONK
    put(clop() * 0.6, A.T_TAP - 0.05, 1.0, 0.3)
    put(clop() * 0.6, A.T_TAP + 0.1, 1.0, 0.3)
    put(slide(700, 1800, 0.18, 0), A.T_TAP + 0.12, 0.6, 0.0)        # yelp
    put(whoosh(0.3, 400, 3500), A.T_SELF_BONK - 0.3, 1.0, 0.0)
    put(clang(620, 1.4), A.T_SELF_BONK, 1.3, 0.0)
    put(boing(200, 0.6), A.T_SELF_BONK + 0.02, 0.8, 0.0)
    for k in range(7):                                             # dizzy twinkles
        put(twinkle(1400 + 300 * (k % 3)), A.T_SELF_BONK + 0.25 + k * 0.17, 0.7,
            0.5 * np.sin(k * 1.3))
    put(raspberry(), A.T_RASP, 1.2, -0.2)
    put(whoosh(0.3, 300, 2000), A.T_HAT_UP - 0.1, 0.6, 0.0)

    # --- waiting: tick... tick...
    t = 16.5
    k = 0
    while t < A.T_SINK - 0.1:
        put(tick(2200 if k % 2 == 0 else 1700), t, 0.8, 0.0)
        t += 0.5
        k += 1
    put(blip(2400, 900, 0.05, 0.3), A.T_SWEAT + 0.8, 1.0, -0.2)     # sweat drop
    put(blip(420, 250, 0.16, 0.5), 18.95, 1.0, -0.2)               # nervous gulp
    for tw in (18.7, 19.2):
        put(squeak(500, 0.15), tw, 0.4, 0.3)                       # tomato wobbles

    # --- SHLOOP
    put(shloop(), A.T_SINK, 1.4, 0.3)
    put(thump(0.6), A.T_SINK + 0.3, 0.6, 0.3)
    for k, n in enumerate((55, 54, 53)):                           # dun... dun... dunnn
        put(pluck(note(n), 0.8 if k < 2 else 1.6, 0.25, 0.2), A.T_NOTICE + k * 0.35, 1.0, 0.0)
    put(boing(110, 0.5), A.T_NOTICE + 0.05, 0.6, -0.1)              # jaw drops

    # --- frantic digging
    put(whoosh(0.4, 300, 2500), 23.9, 0.9, 0.0)
    t = 24.45
    while t < A.T_HEAD_OUT - 0.1:
        put(scrape(), t, 0.9, rng.uniform(-0.3, 0.3))
        if rng.random() < 0.6:
            put(clop() * 0.35, t + rng.uniform(0.2, 0.5), 0.5, rng.uniform(-0.7, 0.7))
        t += 1 / 6.8
    put(blip(300, 900, 0.08, 0.5), A.T_HEAD_OUT, 1.0, 0.0)          # head pops out

    # --- the vine shoots up, Dig munches
    put(B.thump(1.2), A.T_SPROUT - 0.3, 0.8, -0.5)
    put(slide(200, 1400, 0.9, 4), A.T_SPROUT, 0.7, -0.5)
    put(boing(300, 0.5), A.T_SPROUT + 0.85, 0.6, -0.5)
    put(rustle(1.0), A.T_SPROUT + 0.1, 1.0, -0.5)
    t = A.T_SPROUT + 1.0
    while t < 35.6:
        if not (A.T_TOSS - 0.4 < t < A.T_TOSS + 0.6):
            put(crunch(), t, 0.6, -0.5)
        t += 1 / 4.4

    # --- the toss... plop on the hat
    put(whoosh(0.3, 600, 3000), A.T_TOSS - 0.05, 0.7, -0.4)
    put(slide(800, 1600, 0.5, 0) * 0.6, A.T_TOSS, 0.6, -0.2)
    put(slide(1600, 600, 0.5, 0) * 0.6, A.T_TOSS + 0.5, 0.6, 0.1)
    put(splat() * 0.5, A.T_LAND_HAT, 1.0, 0.1)
    put(boing(520, 0.35), A.T_LAND_HAT + 0.01, 0.5, 0.1)
    put(ding(), A.T_STARE, 1.0, 0.0)

    out = B.mix[: int(SR * DUR)]
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.6 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "gnome_alone.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
