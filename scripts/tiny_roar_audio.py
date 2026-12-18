"""Soundtrack for Wondoodle's "Tiny Roar": synthesised music and cartoon
sound effects, timed to the beats in animations/tiny_roar.py.  numpy only.

    python scripts/tiny_roar_audio.py   ->  output/audio/tiny_roar.wav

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
from waterhole_ep1_audio import (SR, band, blip, env, note, noise,  # noqa: E402
                                 pluck, put, slide, squeak, thump, tt)
from waterhole_ep2_audio import creak, inhale, music, whoosh  # noqa: E402
from gnome_alone_audio import add, birds, raspberry, rustle  # noqa: E402
from toasty_audio import hiccup, sigh  # noqa: E402

DUR = 36.0
rng = np.random.default_rng(66)


# ---------------------------------------------------------------- sounds

def mew(f=820, d=0.32, g=0.5, wobble=0.0):
    """A tiny kitten mew: up, then down, a little nasal."""
    t = tt(d)
    u = t / d
    fr = f * (0.85 + 0.35 * np.sin(np.pi * np.minimum(u * 1.3, 1.0))) \
        * (1 + wobble * np.sin(2 * np.pi * 26 * t))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    s = band(s, 300, 5000)
    return s * np.sin(np.pi * u) ** 0.7 * g * 0.6


def echo(sig, delays=(0.09, 0.19), fall=0.35):
    out = np.zeros(len(sig) + int(SR * (delays[-1] + 0.01)))
    out[:len(sig)] += sig
    for k, dl in enumerate(delays):
        i = int(SR * dl)
        out[i:i + len(sig)] += sig * fall ** (k + 1)
    return out


def gargle(d=0.5):
    t = tt(d)
    burble = band(noise(d), 150, 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 24 * t)))
    tone = np.sin(2 * np.pi * (180 + 30 * np.sin(2 * np.pi * 9 * t)) * t) * 0.3
    return (burble * 0.35 + tone * 0.25) * np.sin(np.pi * t / d) ** 0.5


def slurp(d=0.4):
    t = tt(d)
    return band(noise(d), 500, 3000) * np.sin(np.pi * t / d) * \
        (0.6 + 0.4 * np.sin(2 * np.pi * 18 * t)) * 0.3


def spray():
    d = 0.35
    return band(noise(d), 1500, 8000) * env(d, 0.002, 0.1) * 0.35


def pad_step():
    return add(blip(160, 110, 0.06, 0.35), band(noise(0.04), 300, 1500) * env(0.04, 0.001, 0.01) * 0.1)


def roar(d=2.0):
    """The giant ROAR: a growling saw with a noisy throat, a sub-bass
    thump and a long tail."""
    t = tt(d)
    f = 95 * (1 + 0.25 * np.exp(-t / 0.12)) * (1 + 0.04 * np.sin(2 * np.pi * 6 * t)) \
        * (0.75 + 0.25 * np.exp(-t / 0.8))
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1.0) - 1
    throat = band(saw * (0.7 + 0.3 * np.sin(2 * np.pi * 31 * t)), 60, 2400)
    breath = band(noise(d), 200, 3500) * 0.6
    shape = np.minimum(t / 0.03, 1) * np.exp(-t / 0.75)
    sub = band(noise(d), 25, 120) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.6) * 1.6
    return add((throat + breath) * shape * 0.9 + sub, thump(1.8) * 0.9)


def poof():
    d = 0.4
    return band(noise(d), 600, 5000) * env(d, 0.002, 0.12) * 0.45


def snicker(n=3, f=1500):
    out = np.zeros(int(SR * (0.12 * n + 0.1)))
    for k in range(n):
        s = slide(f * (1 - 0.04 * k), f * 0.8, 0.07, 30) * 0.3 \
            + band(noise(0.07), 1500, 5000) * env(0.07, 0.003, 0.03) * 0.25
        i = int(SR * 0.12 * k)
        out[i:i + len(s)] += s
    return out


def cackle(d, f=1250, rate=6.5):
    """Pip laughing: a run of squawky "ha"s."""
    out = np.zeros(int(SR * d) + SR // 4)
    n = int(d * rate)
    for k in range(n):
        ff = f * rng.uniform(0.9, 1.15)
        dd = rng.uniform(0.08, 0.11)
        s = slide(ff * 1.2, ff * 0.75, dd, 25) * 0.35 + \
            band(noise(dd), 1200, 4500) * env(dd, 0.004, dd / 2) * 0.3
        i = int(SR * k / rate)
        out[i:i + len(s)] += s
    return out


def river(d):
    t = tt(d)
    return band(noise(d), 400, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.21 * t)) * 0.08


# ----------------------------------------------------------------- music

# C major, a bouncy marimba strut
MEL_A = [72, None, 76, 79, 76, None, 72, None, 74, 76, 77, None, 76, 74, 72, None,
         72, None, 76, 79, 81, 79, 76, None, 74, 72, 71, 74, 72, None, None, None]
BASS_A = [36, 43, 41, 43, 36, 43, 38, 43]
# the slump: slow and sad (minor)
MEL_S = [72, None, 70, 68, 67, None, None, None, 68, None, 67, 63, 60, None, None, None]
BASS_S = [36, 32, 31, 31]
# cheeky reprise for the treetop
MEL_H = [79, 76, 72, 76, 79, None, 84, None]


def main():
    from animations import tiny_roar as A

    put(river(A.T_ROAR), 0, 1.0, 0.6)
    birds(A.T_ROAR - 0.3)
    put(B.wind(DUR), 0, 0.4)

    # --- music
    music(0.0, A.T_SLUMP - 0.2, 108, MEL_A, BASS_A, 0.6)
    music(A.T_SLUMP + 0.3, 25.8, 70, MEL_S, BASS_S, 0.45)
    music(A.T_PULL + 0.1, 35.4, 120, MEL_H, BASS_A, 0.5)
    for k, n in enumerate((72, 76, 79, 84)):                       # button at the end
        put(pluck(note(n), 0.6, 0.15, 0.3), 35.35 + k * 0.07, 0.8, 0.1)

    # footsteps
    for t0, t1 in (A.T_ENTER, (A.T_TRY3, A.T_TRY3 + 1.0), (A.T_TRY4, A.T_TRY4 + 1.0)):
        for k in range(int((t1 - t0) * 4.8)):
            put(pad_step(), t0 + k / 4.8, 0.7, -0.1 if k % 2 else 0.1)

    # --- try 1: big breath... mew
    put(inhale(1.2), A.T_TRY1 + 0.1, 1.1, 0.0)
    put(mew(820), A.T_MEW1, 1.2, 0.0)
    put(snicker(3), 4.9, 0.9, 0.5)
    put(slide(500, 750, 0.25, 4) * 0.2, 5.3, 0.6, 0.0)             # "huh?"

    # --- try 2: balloon chest... squeak... raspberry
    put(inhale(1.6), A.T_TRY2 + 0.1, 1.2, 0.0)
    put(slide(250, 600, 1.4, 3) * 0.12, A.T_TRY2 + 0.2, 0.8, 0.0)   # inflating
    put(squeak(1900, 0.14), A.T_SQUEAK, 1.0, 0.0)
    put(raspberry(0.65), A.T_DEFLATE, 1.1, 0.0)
    put(cackle(2.0), 9.85, 0.9, 0.5)

    # --- try 3: gargle... blub-mew
    put(slurp(0.5), A.T_DRINK[0] + 0.05, 0.9, 0.2)
    put(gargle(0.55), A.T_GARGLE[0], 1.1, 0.1)
    put(mew(700, 0.35, wobble=0.12), A.T_BLUB, 1.2, 0.1)
    put(spray(), A.T_BLUB, 0.8, 0.2)
    for k in range(6):
        put(blip(rng.uniform(400, 700), rng.uniform(900, 1400), 0.05, 0.3),
            A.T_BLUB + 0.05 + 0.08 * k, 0.6, 0.2)
    put(cackle(2.3, rate=7.5), 14.4, 1.0, 0.5)
    put(slide(1600, 900, 0.5, 2) * 0.3, 15.25, 0.7, 0.5)            # whoa (nearly falls)

    # --- try 4: into the log... mew... mew... mew
    put(mew(900, 0.3), A.T_SHOUT, 1.2, -0.1)
    for k, te in enumerate(A.T_ECHO):
        put(echo(mew(900 - 30 * k, 0.28)), te, 0.7 * 0.62 ** k, -0.6)
    put(cackle(1.5), 19.25, 0.9, 0.5)

    # --- the slump, the hiccups
    put(sigh(1.3), A.T_SLUMP + 0.2, 1.2, 0.0)
    put(hiccup(), A.T_HIC1, 1.1, 0.0)
    put(hiccup(), A.T_HIC2, 1.2, 0.0)
    put(snicker(2, 1600), A.T_HIC1 + 0.15, 0.6, 0.5)
    put(snicker(2, 1600), A.T_HIC2 + 0.15, 0.6, 0.5)
    put(inhale(0.5), 25.6, 0.9, 0.0)

    # --- ROAR
    put(roar(), A.T_ROAR, 1.6, 0.0)
    put(whoosh(1.4, 150, 3000), A.T_ROAR + 0.25, 1.0, 0.0)
    put(rustle(1.6), A.T_ROAR + 0.3, 1.0, -0.4)
    put(rustle(1.6), A.T_ROAR + 0.4, 1.0, 0.4)
    put(poof(), A.T_ROAR + 0.3, 0.9, 0.5)
    put(slide(700, 1500, 0.3, 0) * 0.25, A.T_LEAP[0] + 0.05, 0.8, -0.3)   # yelp
    put(whoosh(0.3, 500, 3000), A.T_LEAP[1] - 0.1, 0.6, -0.4)      # grabs the tree

    # --- silence... creak... the leaf
    put(creak(1.2, 80, 130), A.T_SILENCE + 0.3, 0.7, -0.5)
    put(creak(1.0, 100, 70), A.T_SILENCE + 2.2, 0.55, 0.4)
    put(rustle(0.5), A.T_COVER - 0.15, 0.6, 0.3)
    put(blip(1300, 1500, 0.04, 0.25), 30.9, 0.5, 0.2)              # blink
    put(blip(1300, 1500, 0.04, 0.25), 32.4, 0.5, 0.2)

    # --- the treetop: hic... mew
    put(whoosh(1.0, 200, 1500), A.T_PULL, 0.5, 0.0)
    put(hiccup(), A.T_LASTHIC, 0.9, -0.2)
    put(mew(1050, 0.25, 0.4), A.T_LASTHIC + 0.48, 1.0, -0.2)

    out = B.mix[: int(SR * DUR)]
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.6 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "tiny_roar.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
