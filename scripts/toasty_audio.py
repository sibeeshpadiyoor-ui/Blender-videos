"""Soundtrack for Wondoodle's "Toasty": synthesised music and cartoon sound
effects, timed to the beats in animations/toasty.py.  numpy only.

    python scripts/toasty_audio.py   ->  output/audio/toasty.wav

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
from waterhole_ep1_audio import (SR, band, blip, boing, env, note, noise,  # noqa: E402
                                 pluck, put, slide, thump, tt)
from waterhole_ep2_audio import inhale, music, twinkle, whoosh  # noqa: E402
from gnome_alone_audio import add, crunch, ding  # noqa: E402

DUR = 36.0
rng = np.random.default_rng(55)


# ---------------------------------------------------------------- sounds

def puff(d=0.45, lo=200, hi=1600, g=0.4):
    """A soft breathy blow (the smoke rings)."""
    t = tt(d)
    return band(noise(d), lo, hi) * np.sin(np.pi * t / d) ** 1.5 * g


def bubble_blow():
    """A wobbly rising bloop as the bubble swells."""
    d = 0.4
    t = tt(d)
    f = 300 + 500 * (t / d) + 40 * np.sin(2 * np.pi * 14 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(d, 0.02, 0.1) * 0.3


def bubble_pop():
    return add(blip(900, 2600, 0.04, 0.55),
               band(noise(0.06), 2000, 9000) * env(0.06, 0.0005, 0.015) * 0.3)


def hiccup():
    return add(blip(500, 1100, 0.07, 0.6), band(noise(0.05), 600, 3000) * env(0.05, 0.001, 0.02) * 0.3)


def tss(d=0.55):
    """The spark fizzles out."""
    t = tt(d)
    return band(noise(d), 2000, 6000) * np.exp(-t / 0.18) * np.minimum(t / 0.02, 1) * 0.2


def sigh(d=1.1):
    t = tt(d)
    breath = band(noise(d), 300, 2200) * np.sin(np.pi * t / d) * 0.25
    voice = slide(330, 200, d, 3) * np.sin(np.pi * t / d) * 0.12
    return breath + voice


def rumble(d):
    """Building drum roll + low rumble for the wind-up."""
    t = tt(d)
    grow = (t / d) ** 1.6
    low = band(noise(d), 30, 160) * grow * 1.3
    rate = 8 + 16 * (t / d)
    roll = band(noise(d), 120, 900) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(rate) / SR))) * grow * 0.4
    return low + roll


def fwoosh(d=1.6):
    t = tt(d)
    body = band(noise(d), 60, 2500) * np.minimum(t / 0.04, 1) * np.exp(-t / 0.55)
    roar = band(noise(d), 40, 220) * np.minimum(t / 0.02, 1) * np.exp(-t / 0.8) * 1.4
    return add(body * 0.9 + roar, thump(1.6) * 0.8)


def crackle(d):
    out = np.zeros(int(SR * d))
    n = int(d * 14)
    for _ in range(n):
        i = int(rng.uniform(0, d - 0.03) * SR)
        c = band(noise(0.02), 1200, 4500) * env(0.02, 0.002, 0.006) * rng.uniform(0.1, 0.25)
        out[i:i + len(c)] += c
    return out


def flutter(d=0.6):
    t = tt(d)
    return band(noise(d), 800, 4000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) \
        * np.sin(np.pi * t / d) * 0.3


def chomp():
    return add(crunch() * 1.4, blip(260, 160, 0.08, 0.4))


def crickets(d):
    for _ in range(int(d * 1.2)):
        put(B.cricket(), rng.uniform(0.3, d - 0.6), 0.25, rng.uniform(-0.8, 0.8))


# ----------------------------------------------------------------- music

# F major, a gentle campfire lullaby on plucked strings
MEL_A = [72, None, 69, None, 70, 72, 74, None, 72, None, 69, 67, 65, None, None, None,
         69, None, 72, None, 77, 76, 74, None, 72, 70, 69, 67, 69, None, None, None]
BASS_A = [41, 48, 46, 41, 45, 48, 46, 48]
# after the sigh: the same tune, slow and sad (minor)
MEL_S = [68, None, 65, None, 67, None, 65, 63, 60, None, None, None]
BASS_S = [41, 39, 36, 36]
# happy reprise from the grin
MEL_H = [72, 74, 76, 77, 79, None, 77, None, 76, 74, 72, None, 77, None, None, None]


def main():
    from animations import toasty as A

    put(B.wind(DUR), 0, 0.5)
    crickets(A.T_FWOOSH - 0.5)

    # --- music
    music(0.0, A.T_SIGH, 100, MEL_A, BASS_A, 0.7)
    music(A.T_SIGH + 0.6, A.T_WIND[0] + 0.2, 70, MEL_S, BASS_S, 0.5)
    music(A.T_GRIN, A.T_NOTICE - 0.2, 116, MEL_H, BASS_A, 0.6)
    for k, n in enumerate((65, 69, 72, 77)):                       # button at the end
        put(pluck(note(n), 0.6, 0.15, 0.3), 35.3 + k * 0.08, 0.8, 0.1)

    # --- try 1: a big breath... a lazy smoke ring
    put(inhale(1.0), A.T_TRY1 + 0.1, 1.0, 0.1)
    put(puff(0.6), A.T_RING, 1.0, 0.2)
    put(slide(500, 380, 0.5, 3) * 0.3, A.T_RING + 0.1, 0.6, 0.3)   # "fwoo..."
    put(blip(900, 700, 0.06, 0.3), A.T_RING + 2.4, 0.6, 0.3)       # the ring settles: tink
    for k in (0, 1):
        put(blip(1300, 1500, 0.04, 0.25), 6.7 + 0.25 * k, 0.5, 0.0)  # blink blink

    # --- try 2: bubble
    put(inhale(1.0), A.T_TRY2 + 0.1, 1.1, 0.1)
    put(bubble_blow(), A.T_BUBBLE, 1.0, 0.2)
    put(boing(500, 0.3) * 0.5, A.T_POP - 0.12, 0.6, 0.3)
    put(bubble_pop(), A.T_POP, 1.0, 0.3)
    put(slide(400, 700, 0.3, 4) * 0.25, 11.2, 0.7, 0.0)            # "huh?"

    # --- try 3: hic! spark... tss
    put(inhale(0.5), A.T_TRY3 + 0.1, 0.9, 0.1)
    put(hiccup(), A.T_HIC, 1.1, 0.0)
    put(twinkle(2400), A.T_SPARK, 0.8, 0.2)
    put(crackle(0.5), A.T_SPARK + 0.5, 0.6, 0.3)
    put(tss(), A.T_FIZZLE, 1.0, 0.3)
    put(sigh(), A.T_SIGH, 1.2, 0.0)

    # --- the wind-up
    put(rumble(A.T_FWOOSH - 18.6), 18.6, 1.0, 0.0)
    put(slide(200, 900, A.T_FWOOSH - 19.0, 2) * 0.12, 19.0, 1.0, 0.0)   # rising whine
    for k in range(3):
        put(flutter(), A.T_BIRDS + 0.18 * k, 0.9, 0.5 - 0.3 * k)
        put(B.chirp_bird(), A.T_BIRDS + 0.18 * k + 0.05, 0.5, 0.5 - 0.3 * k)
    put(inhale(0.9), A.T_FWOOSH - 1.0, 1.2, 0.0)

    # --- FWOOSH, then quiet
    put(fwoosh(), A.T_FWOOSH, 1.5, 0.0)
    put(whoosh(0.8, 200, 3000), A.T_FWOOSH, 0.9, 0.2)
    put(crackle(DUR - A.T_FLASH - 0.4), A.T_FLASH + 0.4, 0.9, -0.2)
    put(ding(1760), A.T_CLEAR - 0.1, 1.2, 0.0)                     # perfectly golden
    put(twinkle(2637), A.T_CLEAR, 0.7, 0.1)
    put(blip(400, 1400, 0.18, 0.5), A.T_GRIN, 0.8, 0.0)            # grin "ding!"

    # --- the reveal, the bite, the tail
    put(whoosh(1.0, 200, 1500), A.T_PULL, 0.6, 0.0)
    put(chomp(), A.T_BITE, 1.2, 0.0)
    for k in range(4):
        put(crunch() * 0.6, A.T_BITE + 0.3 + 0.22 * k, 0.8, 0.0)
    put(slide(600, 1500, 0.25, 0) * 0.4, A.T_NOTICE + 0.1, 0.8, -0.2)   # yelp
    put(puff(0.5, 200, 1400, 0.45), A.T_PUFF, 1.1, -0.3)
    put(slide(450, 300, 0.4, 3) * 0.25, A.T_PUFF + 0.1, 0.6, -0.3)

    out = B.mix[: int(SR * DUR)]
    out = out / max(np.percentile(np.abs(out), 99.7), 1e-6) * 0.75
    out = np.tanh(out * 1.3) / np.tanh(1.3) * 0.9
    fade = np.minimum(np.arange(len(out)) / (0.05 * SR), 1)[:, None]
    fade = fade * np.minimum((len(out) - np.arange(len(out))) / (0.6 * SR), 1)[:, None]
    out *= fade
    pcm = (np.clip(out, -0.98, 0.98) * 32767).astype("<i2")
    dst = ROOT / "output" / "audio" / "toasty.wav"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(dst), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("wrote", dst)


if __name__ == "__main__":
    main()
