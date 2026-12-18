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
                                 put, slide, squeak, thump, tt)
from waterhole_ep2_audio import creak, inhale, whoosh  # noqa: E402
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


def _resonate(x, freqs, bw):
    """Time-varying two-pole resonator: freqs is per-sample centre Hz."""
    y = np.zeros_like(x)
    r = np.exp(-np.pi * bw / SR)
    a2 = r * r
    a1s = -2 * r * np.cos(2 * np.pi * freqs / SR)
    g = 1 - r
    y1 = y2 = 0.0
    for n in range(len(x)):
        v = g * x[n] - a1s[n] * y1 - a2 * y2
        y2, y1 = y1, v
        y[n] = v
    return y


def _smooth_noise(d, rate):
    """Slowly wandering random curve in [-1, 1] (rate = changes/sec)."""
    k = max(2, int(d * rate) + 2)
    pts = rng.uniform(-1, 1, k)
    return np.interp(np.linspace(0, k - 1, int(d * SR)), np.arange(k), pts)


def roar(d=2.3):
    """The giant ROAR, built like a real big-cat roar: a rough, irregular
    glottal source (jitter, period doubling, breath) through a throat that
    opens on "AAA" and closes to "OOUGH", with a chest layer an octave
    down and a jungle echo."""
    t = tt(d)
    u = t / d
    f0 = 120 + 80 * np.minimum(t / 0.25, 1) - 85 * np.clip((t - 0.35) / (d - 0.35), 0, 1)
    f0 = f0 * (1 + 0.05 * _smooth_noise(d, 30) + 0.02 * _smooth_noise(d, 9))
    ph = np.cumsum(f0) / SR
    frac = ph % 1.0
    pulse = np.where(frac < 0.45, np.sin(np.pi * frac / 0.45) ** 2, 0.0)
    pulse = np.diff(pulse, prepend=0.0) * 40          # glottal flow derivative
    odd = (np.floor(ph) % 2) * 2 - 1                  # alternate pulses -> f0/2 roughness
    pulse *= 1 + 0.35 * odd * np.clip(t / 0.4, 0, 1)
    rough = 1 + 0.3 * _smooth_noise(d, 60)
    breath = noise(d) * (0.25 + 0.5 * np.clip((t - 1.4) / 0.8, 0, 1))
    src = pulse * rough + breath * (0.4 + 0.6 * np.where(frac < 0.5, 1.0, 0.4))
    vowel = np.clip((t - 0.5) / 1.3, 0, 1) ** 0.8     # AAA -> OOO
    out = np.zeros_like(t)
    for (fa, fo, bw, g) in ((780, 420, 130, 1.0), (1250, 780, 160, 0.7),
                            (2600, 2350, 250, 0.35), (3500, 3300, 320, 0.18)):
        fr = fa + (fo - fa) * vowel
        out += _resonate(src, fr, bw) * g
    chest = band(out, 40, 400)
    chest = np.interp(np.arange(len(t)) * 0.5, np.arange(len(t)), chest)  # an octave down
    out = out + chest * 0.8
    shape = np.clip(t / 0.15, 0, 1) ** 1.5 * (1 - np.clip((t - 1.3) / (d - 1.3), 0, 1) ** 1.3)
    out = band(out * shape, 50, 6000)
    out /= np.max(np.abs(out)) + 1e-9
    wet = np.zeros(len(out) + int(0.6 * SR))
    wet[:len(out)] += out
    for dl, gn in ((0.11, 0.32), (0.19, 0.24), (0.31, 0.17), (0.46, 0.11)):
        i = int(dl * SR)
        wet[i:i + len(out)] += band(out, 80, 2500) * gn
    wet[:int(0.5 * SR)] += thump(1.8)[:int(0.5 * SR)] * 0.5
    wet *= np.clip((len(wet) - np.arange(len(wet))) / (0.4 * SR), 0, 1)
    return wet / np.max(np.abs(wet)) * 1.6


def poof():
    d = 0.4
    return band(noise(d), 600, 5000) * env(d, 0.002, 0.12) * 0.45


def _ha(f0, dd, vowel="a", g=1.0, onset="h", vib=0.0, bend=-0.22):
    """One parrot laugh syllable.  onset "h" = breathy "ha", "n" = nasal,
    sneering "nyah".  vib adds a wobbling, mocking vibrato."""
    h = 0.03 if onset == "h" else 0.05
    d = h + dd
    t = tt(d)
    u = np.clip((t - h) / dd, 0, 1)
    fr = f0 * (1.06 + bend * u) * (1 + vib * np.sin(2 * np.pi * 7 * t)) \
        * (1 + 0.03 * _smooth_noise(d, 40))
    ph = np.cumsum(fr) / SR
    frac = ph % 1.0
    buzz = np.where(frac < 0.25, np.sin(np.pi * frac / 0.25) ** 2, 0.0)
    buzz = np.diff(buzz, prepend=0.0) * 25 * (1 + 0.25 * _smooth_noise(d, 90))
    rel = np.clip((d - t) / 0.025, 0, 1)
    if onset == "h":
        voiced = np.clip((t - h) / 0.008, 0, 1) * rel
        breath = noise(d) * (np.clip(1 - t / (h + 0.01), 0, 1) * 1.2 + 0.12)
    else:
        voiced = np.clip(t / 0.01, 0, 1) * rel
        breath = noise(d) * 0.08
    src = buzz * voiced + breath
    forms = {"a": ((900, 110, 1.0), (2000, 120, 1.0), (3000, 200, 0.6)),
             "e": ((650, 110, 0.8), (2300, 130, 1.0), (3200, 220, 0.6)),
             "i": ((400, 100, 0.6), (2800, 150, 1.0), (3700, 250, 0.6))}[vowel]
    nas = np.clip(1 - (t - 0.0) / h, 0, 1) if onset == "n" else 0.0
    out = 0
    for fq, bw, gg in forms:
        fq_t = fq * (1 - 0.6 * nas) if np.ndim(nas) else np.full(len(t), fq)
        out = out + _resonate(src, fq_t, bw) * gg
    out = band(out, 350, 7500)
    return out / (np.max(np.abs(out)) + 1e-9) * g


def snicker(n=3, f=1500):
    """A suppressed parrot "heh-heh-heh"."""
    gap = 0.13
    out = np.zeros(int(SR * (gap * n + 0.2)))
    for k in range(n):
        s = _ha(f * 0.38 * (1 - 0.03 * k), 0.06, "e", 0.3)
        i = int(SR * gap * k)
        out[i:i + len(s)] += s
    return out


def cackle(d, f=1250, rate=8.0):
    """Pip laughing AT Stripe: a sharp "HA!", a fast sing-song run of
    "ha-ha-ha" bouncing up and down, a long wobbling, sneering "NYAAAH-ha",
    then a wheezy "hee-hee" as he runs out of breath."""
    out = np.zeros(int(SR * d) + SR)
    f0 = f * 0.6

    def at(sig, tpos):
        i = int(SR * tpos)
        n = min(len(sig), len(out) - i)
        if n > 0:
            out[i:i + n] += sig[:n]

    at(_ha(f0 * 1.25, 0.12, "a", 1.0, bend=-0.3), 0.0)          # HA!
    tpos = 0.2
    run_end = max(0.5, d - 0.85)
    k = 0
    while tpos < run_end:
        step = (1.12, 0.95, 1.05, 0.9)[k % 4] * (1 - 0.05 * k / 8)
        at(_ha(f0 * step, 0.055, "a", rng.uniform(0.6, 0.8), bend=-0.12), tpos)
        tpos += 1 / rate
        k += 1
    at(_ha(f0 * 1.15, 0.38, "a", 1.0, onset="n", vib=0.07, bend=-0.35), tpos + 0.02)
    tpos += 0.47
    for m in range(3):                                          # hee-hee wheeze
        at(_ha(f0 * 1.35, 0.045, "i", 0.4 - 0.08 * m, bend=-0.05), tpos)
        tpos += 0.1
    return out * 0.6


def river(d):
    t = tt(d)
    return band(noise(d), 400, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.21 * t)) * 0.08


# ----------------------------------------------------------------- music

# A jungle band unlike the earlier episodes' pluck-and-bass bed:
# wooden marimba, a "sneaky" bassoon bass, bongos, shaker and woodblock.

def marimba(f, d=0.5, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.28) \
        + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t / 0.05) \
        + 0.12 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t / 0.015)
    click = band(noise(d), 1500, 6000) * np.exp(-t / 0.004) * 0.15
    return (s + click) * np.minimum(t / 0.002, 1) * g * 0.5


def bassoon(f, d=0.22, g=1.0):
    """Short reedy staccato bass note (the comic tiptoe bass)."""
    t = tt(d)
    ph = np.cumsum(f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))) / SR
    saw = 2 * (ph % 1.0) - 1
    sq = np.sign(np.sin(2 * np.pi * ph)) * 0.4
    s = band(saw + sq, 40, 900 + 2 * f)
    e = np.minimum(t / 0.015, 1) * np.clip((d - t) / 0.05, 0, 1)
    return s * e * g * 0.28


def bongo(high=True, g=1.0):
    d = 0.18
    t = tt(d)
    f0 = 420 if high else 290
    f = f0 * (1 + 0.5 * np.exp(-t / 0.01))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.06 if high else 0.09))
    slap = band(noise(d), 1200, 6000) * np.exp(-t / 0.006) * 0.35
    return (body + slap) * g * 0.45


def shaker(g=1.0):
    d = 0.09
    t = tt(d)
    return band(noise(d), 6000, 12000) * np.sin(np.pi * t / d) ** 2 * g * 0.08


def woodblock(g=1.0):
    d = 0.08
    t = tt(d)
    return (np.sin(2 * np.pi * 1180 * t) + 0.4 * np.sin(2 * np.pi * 2650 * t)) \
        * np.exp(-t / 0.018) * g * 0.25


BONGO_PAT = "H.LH..L.H.LH.LL."   # 16 sixteenths per bar: H high, L low


def jungle_music(t0, t1, bpm, melody, bass, gain=1.0, drums=True, mel_pan=0.25):
    six = 60 / bpm / 4
    i = 0
    t = t0
    while t < t1 - 0.05:
        if i % 2 == 0:
            m = melody[(i // 2) % len(melody)]
            if m is not None:
                put(marimba(note(m)), t, gain, mel_pan)
                if drums:     # tremolo double-hit for sparkle
                    put(marimba(note(m), 0.3, 0.35), t + six * 0.5, gain, mel_pan)
        if i % 4 == 0:
            b = bass[(i // 4) % len(bass)]
            if b is not None:
                put(bassoon(note(b), 0.22 if drums else 0.6), t, gain, -0.25)
        if drums:
            c = BONGO_PAT[i % 16]
            if c != ".":
                put(bongo(c == "H", 0.9 if i % 4 == 0 else 0.6), t, gain, -0.4 if c == "H" else 0.1)
            if i % 2 == 1:
                put(shaker(1.0 if i % 4 == 3 else 0.6), t, gain, 0.5)
            if i % 32 == 28:
                put(woodblock(), t, gain, 0.3)
        i += 1
        t += six


# D dorian, a sneaky jungle strut (eighth notes)
MEL_A = [62, None, 65, 67, 69, None, 67, 65, 62, None, 60, 62, 65, None, None, None,
         62, None, 65, 67, 69, 72, 71, 69, 67, 65, 64, 65, 62, None, None, None]
BASS_A = [38, 45, 36, 43, 38, 45, 41, 45]
# the slump: lonely marimba, low and slow (D minor)
MEL_S = [69, None, 67, None, 65, None, 64, None, 62, None, None, None, 61, None, 62, None]
BASS_S = [38, 34, 33, 33]
# cheeky treetop reprise (D major brightening)
MEL_H = [74, 69, 66, 69, 74, None, 78, None, 76, 74, 71, 74, 69, None, None, None]
BASS_H = [38, 45, 43, 45]


def main():
    from animations import tiny_roar as A

    put(river(A.T_ROAR), 0, 1.0, 0.6)
    birds(A.T_ROAR - 0.3)
    put(B.wind(DUR), 0, 0.4)

    # --- music
    jungle_music(0.0, A.T_SLUMP - 0.2, 104, MEL_A, BASS_A, 0.24)
    jungle_music(A.T_SLUMP + 0.3, 25.8, 64, MEL_S, BASS_S, 0.24, drums=False)
    jungle_music(A.T_PULL + 0.1, 35.4, 118, MEL_H, BASS_H, 0.24)
    for k, n in enumerate((62, 66, 69, 74)):                       # button at the end
        put(marimba(note(n), 0.7), 35.3 + k * 0.06, 0.9, 0.1)
    put(bongo(False), 35.3 + 0.24, 0.9, -0.2)
    put(woodblock(), 35.3 + 0.3, 0.8, 0.3)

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
    put(cackle(2.0), 9.85, 1.15, 0.5)

    # --- try 3: gargle... blub-mew
    put(slurp(0.5), A.T_DRINK[0] + 0.05, 0.9, 0.2)
    put(gargle(0.55), A.T_GARGLE[0], 1.1, 0.1)
    put(mew(700, 0.35, wobble=0.12), A.T_BLUB, 1.2, 0.1)
    put(spray(), A.T_BLUB, 0.8, 0.2)
    for k in range(6):
        put(blip(rng.uniform(400, 700), rng.uniform(900, 1400), 0.05, 0.3),
            A.T_BLUB + 0.05 + 0.08 * k, 0.6, 0.2)
    put(cackle(2.3, rate=8.5), 14.4, 1.25, 0.5)
    put(slide(1600, 900, 0.5, 2) * 0.3, 15.25, 0.7, 0.5)            # whoa (nearly falls)

    # --- try 4: into the log... mew... mew... mew
    put(mew(900, 0.3), A.T_SHOUT, 1.2, -0.1)
    for k, te in enumerate(A.T_ECHO):
        put(echo(mew(900 - 30 * k, 0.28)), te, 0.7 * 0.62 ** k, -0.6)
    put(cackle(1.5), 19.25, 1.15, 0.5)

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
