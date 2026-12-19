"""Soundtrack for Wondoodle's "Bubble Trouble": synthesised music and cartoon
sound effects, timed to the beats in animations/bubble_trouble.py.  numpy only.

    python scripts/bubble_trouble_audio.py
        ->  output/audio/bubble_trouble.wav        (the mix)
        ->  output/audio/bubble_trouble_music.wav  (the music bed alone, for the level test)

A new instrument set for this episode: pizzicato strings, celesta, brushed
snare and a soft kick, playing a sneaky tiptoe, a sulk, a tense build and a
floaty waltz.  Bloop's giggle is a bubbly, teasing "hee-hee" from underwater.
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
                                 put, slide, tt)
from waterhole_ep2_audio import inhale, whoosh  # noqa: E402
from gnome_alone_audio import add, birds  # noqa: E402
from tiny_roar_audio import (_ha, _resonate, _smooth_noise, pad_step,  # noqa: E402
                             slurp)

DUR = 36.0
rng = np.random.default_rng(77)
MUSIC = np.zeros_like(B.mix)


def put_music(sig, t, gain=1.0, pan=0.0):
    """Music goes into the mix and into its own bed (for the level test)."""
    before = B.mix.copy() if False else None  # noqa: F841
    i = int(t * SR)
    s = sig[: max(len(B.mix) - i, 0)]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    for arr in (B.mix, MUSIC):
        arr[i:i + len(s), 0] += s * gain * l * 1.41
        arr[i:i + len(s), 1] += s * gain * r * 1.41


# ------------------------------------------------------------ instruments

def pizz(f, d=0.35, g=1.0):
    """Plucked string: a short, woody, slightly nasal pizzicato."""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) * np.exp(-t / 0.05) \
        + 0.25 * np.sin(6 * np.pi * f * t) * np.exp(-t / 0.03)
    body = band(noise(d), 200, 1200) * np.exp(-t / 0.008) * 0.2
    return (s * np.exp(-t / 0.11) + body) * np.minimum(t / 0.002, 1) * g * 0.45


def celesta(f, d=0.9, g=1.0):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.45) \
        + 0.4 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.18) \
        + 0.2 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t / 0.05)
    return s * np.minimum(t / 0.002, 1) * g * 0.28


def brush(g=1.0, d=0.16):
    t = tt(d)
    return band(noise(d), 2500, 9000) * np.sin(np.pi * t / d) ** 1.5 * g * 0.1


def kick(g=1.0):
    d = 0.25
    t = tt(d)
    f = 110 * np.exp(-t / 0.05) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * g * 0.5


def tiptoe_music(t0, t1, bpm, mel, bass, gain, brushes=True):
    """Sneaky staccato: pizz bass on the beat, celesta melody in eighths."""
    e = 60 / bpm / 2
    i, t = 0, t0
    while t < t1 - 0.05:
        if i % 2 == 0:
            b = bass[(i // 2) % len(bass)]
            if b is not None:
                put_music(pizz(note(b), 0.3), t, gain, -0.3)
            if brushes and i % 4 == 0:
                put_music(kick(0.5), t, gain, 0.0)
        m = mel[i % len(mel)]
        if m is not None:
            put_music(celesta(note(m), 0.5), t, gain * 0.8, 0.3)
        if brushes and i % 2 == 1:
            put_music(brush(0.8 if i % 4 == 3 else 0.5), t, gain, 0.5)
        i += 1
        t += e


def waltz(t0, t1, bpm, chords, gain):
    """Floaty 3/4: pizz bass on 1, celesta chord on 2 and 3, sparkle runs."""
    beat = 60 / bpm
    bar = 0
    t = t0
    while t < t1 - 0.05:
        root, third, fifth = chords[bar % len(chords)]
        put_music(pizz(note(root - 12), 0.5), t, gain, -0.3)
        for k in (1, 2):
            for n in (third, fifth, root + 12):
                put_music(celesta(note(n), 0.7, 0.45), t + k * beat, gain, 0.25)
        if bar % 2 == 1:
            for k, n in enumerate((root + 12, third + 12, fifth + 12, root + 24)):
                put_music(celesta(note(n), 0.5, 0.35), t + 2.5 * beat + k * beat / 6, gain, 0.4)
        bar += 1
        t += 3 * beat


def tension(t0, t1, gain):
    """Ticking repeated pizz notes, faster and higher, for the crouch."""
    t = t0
    k = 0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        put_music(pizz(note(50 + int(6 * u)), 0.18, 0.8 + 0.4 * u), t, gain, -0.1)
        put_music(pizz(note(57 + int(6 * u)), 0.18, 0.6), t + 0.02, gain, 0.2)
        t += 0.28 - 0.18 * u
        k += 1


# ----------------------------------------------------------------- sounds

def bubble_blow(d=0.35, f0=300, f1=900):
    """Underwater 'blub' rising into a bubble."""
    out = np.zeros(int(SR * d) + SR // 10)
    n = 4
    for k in range(n):
        s = blip(f0 * (1 + 0.3 * k), f1 * (1 + 0.25 * k), 0.06, 0.35)
        i = int(SR * d * k / n)
        out[i:i + len(s)] += s
    return band(out, 150, 4000)


def pop(g=1.0):
    d = 0.08
    t = tt(d)
    click = band(noise(d), 1500, 5500) * np.exp(-t / 0.006)
    pip = np.sin(2 * np.pi * np.cumsum(1800 * np.exp(-t / 0.03) + 600) / SR) * np.exp(-t / 0.025)
    return (click * 0.6 + pip * 0.5) * g


def splash(d=0.4, g=1.0):
    t = tt(d)
    return band(noise(d), 400, 6000) * np.exp(-t / 0.09) * np.minimum(t / 0.004, 1) * g * 0.6


def flick():
    d = 0.06
    t = tt(d)
    return band(noise(d), 1200, 7000) * np.sin(np.pi * t / d) * 0.35


def meow(f0=520, d=0.6, g=1.0, muffled=False):
    """'Mrrr-OW': a voiced cat call through a closing vowel."""
    t = tt(d)
    u = t / d
    fr = f0 * (0.8 + 0.45 * np.sin(np.pi * np.minimum(u * 1.2, 1.0))) \
        * (1 + 0.03 * _smooth_noise(d, 30))
    ph = np.cumsum(fr) / SR
    frac = ph % 1.0
    src = np.diff(np.where(frac < 0.35, np.sin(np.pi * frac / 0.35) ** 2, 0.0), prepend=0.0) * 25
    src += noise(d) * 0.05
    f1 = 600 + 500 * np.sin(np.pi * np.minimum(u * 1.4, 1.0))
    f2 = 1300 + 700 * np.sin(np.pi * np.minimum(u * 1.4, 1.0)) - 400 * u
    out = _resonate(src, f1, 140) + 0.8 * _resonate(src, f2, 180) + 0.3 * _resonate(src, np.full(len(t), 3000.0), 300)
    out *= np.sin(np.pi * u) ** 0.5
    out = band(out, 150, 1400 if muffled else 6000)
    return out / (np.max(np.abs(out)) + 1e-9) * g


def yowl():
    """The leap: a long, rising-then-falling MRRROWWW."""
    return meow(450, 1.05, 1.0)


def grumble(d=0.7):
    t = tt(d)
    f0 = 95 * (1 + 0.05 * _smooth_noise(d, 25))
    ph = np.cumsum(f0) / SR
    frac = ph % 1.0
    src = np.diff(np.where(frac < 0.4, np.sin(np.pi * frac / 0.4) ** 2, 0.0), prepend=0.0) * 25
    src *= 1 + 0.6 * _smooth_noise(d, 40)
    out = _resonate(src, np.full(len(t), 450.0), 120) + 0.6 * _resonate(src, np.full(len(t), 900.0), 150)
    out *= np.sin(np.pi * t / d) ** 0.6
    return band(out, 60, 2500) / (np.max(np.abs(out)) + 1e-9) * 0.7


def sneeze():
    """Ah... ah... CHOO (a little cat sneeze)."""
    ah1 = _ha(420, 0.18, "a", 0.35, bend=0.2)
    ah2 = _ha(470, 0.22, "a", 0.45, bend=0.25)
    d = 0.25
    t = tt(d)
    burst = band(noise(d), 1000, 5000) * np.exp(-t / 0.05) * np.minimum(t / 0.003, 1)
    choo = add(burst * 0.5, _ha(560, 0.12, "i", 0.6, bend=-0.4) * 0.6)
    out = np.zeros(int(SR * 1.0))
    out[:len(ah1)] += ah1
    i = int(SR * 0.3)
    out[i:i + len(ah2)] += ah2
    i = int(SR * 0.5)
    out[i:i + len(choo)] += choo
    return out


def giggle(d, f=1050, rate=9.0):
    """Bloop laughing at the cat: bubbly 'hee-hee-hee' with a wobble, as if
    from underwater, salted with tiny bubble blips."""
    out = np.zeros(int(SR * d) + SR // 2)
    t = 0.0
    k = 0
    while t < d - 0.1:
        step = (1.12, 0.96, 1.06, 0.9)[k % 4] * (1 - 0.05 * t / d)
        s = _ha(f * step, 0.05, "i" if k % 3 else "e", 0.7 if k else 1.0, bend=-0.1)
        tt_ = np.arange(len(s)) / SR
        s = s * (1 + 0.35 * np.sin(2 * np.pi * 13 * tt_))       # watery wobble
        i = int(SR * t)
        out[i:i + len(s)] += s
        if k % 2 == 0:
            b = blip(500 + 300 * rng.random(), 1200 + 600 * rng.random(), 0.04, 0.25)
            j = int(SR * (t + 0.03))
            out[j:j + len(b)] += b
        t += (1 / rate) * rng.uniform(0.85, 1.15)
        k += 1
    tail = _ha(f * 1.25, 0.25, "i", 0.6, vib=0.08, bend=-0.3)  # a final squeaky "heee"
    i = min(int(SR * (t + 0.03)), len(out) - len(tail))
    out[i:i + len(tail)] += tail
    return band(out, 300, 6000) * 0.55


def big_blow(d=1.3):
    """FWOOOOP: Bloop blows the giant bubble."""
    t = tt(d)
    u = t / d
    air = band(noise(d), 300, 3000) * (0.4 + 0.6 * u)
    tone = np.sin(2 * np.pi * np.cumsum(150 + 350 * u ** 1.5) / SR) * 0.4
    wob = 1 + 0.3 * np.sin(2 * np.pi * 9 * t)
    return (air * 0.5 + tone * wob) * np.minimum(t / 0.05, 1) * np.clip((d - t) / 0.06, 0, 1)


def boing():
    d = 0.7
    t = tt(d)
    f = 140 * (1 + 0.25 * np.sin(2 * np.pi * 7 * t) * np.exp(-t / 0.25))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.3) * 0.7


def shimmer(d):
    out = np.zeros(int(SR * d))
    for k in range(int(d * 6)):
        s = celesta(note(int(rng.choice([79, 81, 84, 86, 88, 91]))), 0.6, 0.25)
        i = int(rng.uniform(0, d - 0.6) * SR)
        out[i:i + len(s)] += s
    return out


# ------------------------------------------------------------------ music

# F major, sneaky tiptoe (eighths)
MEL_A = [65, None, None, 69, None, 72, None, None, 70, None, 69, None, 67, None, None, None,
         65, None, None, 69, None, 72, None, 74, 72, None, 70, 69, 67, None, None, None]
BASS_A = [41, 48, 41, 48, 43, 50, 36, 48]
# sulk: F minor, slow
MEL_S = [68, None, None, None, 67, None, 65, None, 63, None, None, None, None, None, None, None]
BASS_S = [41, None, 39, None]
# floaty waltz (F, Dm, Bb, C)
WALTZ = [(65, 69, 72), (62, 65, 69), (58, 62, 65), (60, 64, 67)]


def main():
    from animations import bubble_trouble as A

    birds(DUR)                                         # garden, through the window
    put(B.wind(DUR) * 0.3, 0, 0.6)

    # --- music (kept well under the effects)
    G = 0.22
    tiptoe_music(0.3, A.T_SULK - 0.1, 112, MEL_A, BASS_A, G)
    tiptoe_music(A.T_SULK, A.T_CROUCH, 66, MEL_S, BASS_S, G, brushes=False)
    tension(A.T_CROUCH + 0.2, A.T_LEAP[0] - 0.05, G)
    waltz(A.T_CATCH + 0.6, A.T_POP - 0.2, 92, WALTZ, G)
    for k, n in enumerate((65, 69, 72, 77)):                       # button
        put_music(celesta(note(n), 1.0, 0.8), A.T_POP + 0.15 + k * 0.05, G * 1.4, 0.1)
    put_music(pizz(note(41), 0.6), A.T_POP + 0.3, G * 1.4, -0.2)

    # --- peek and tiptoe
    put(blip(900, 1300, 0.05, 0.2), 1.6, 0.5, -0.4)               # eyes appear "plink"
    for t0, t1 in ((2.8, 4.4), (6.9, 7.7), (7.9, 9.0), (13.6, 14.2), (21.4, 22.2)):
        for k in range(int((t1 - t0) * 5.2)):
            put(pad_step(), t0 + k / 5.2, 0.55, -0.1 if k % 2 else 0.1)

    # --- try 1: the paw
    put(splash(0.25, 0.5), A.T_DIP - 0.05, 0.8, 0.2)
    put(bubble_blow(0.3), 5.1, 0.9, 0.3)
    put(pop(), A.T_POP1, 0.9, 0.2)
    put(splash(0.3, 0.6), 5.6, 0.9, 0.1)
    for k in range(5):
        put(flick(), 5.75 + 0.18 * k, 0.9, -0.2 + 0.1 * k)
    put(meow(700, 0.3, 0.5), 5.6, 0.8, 0.0)                       # "mrp!"
    put(giggle(1.5), 5.95, 1.0, 0.4)

    # --- try 2: the feather toy
    put(whoosh(0.25, 800, 4000), 9.2, 0.6, 0.2)
    put(splash(0.2, 0.4), A.T_DANGLE + 0.1, 0.6, 0.3)
    put(bubble_blow(0.35, 250, 800), 10.6, 0.9, 0.3)
    put(add(blip(300, 1200, 0.3, 0.4), pop(0.3)), A.T_WRAP + 0.1, 0.8, 0.3)   # "bloop"
    put(shimmer(2.4), 11.0, 0.6, 0.0)
    put(giggle(1.9, 1100), 11.45, 1.0, 0.4)
    put(meow(500, 0.35, 0.5), 12.0, 0.6, -0.1)                    # "mew?" (watching it go)
    put(blip(300, 120, 0.12, 0.5), A.T_DROP + 0.32, 0.9, -0.1)    # stick hits the floor
    put(blip(260, 110, 0.08, 0.3), A.T_DROP + 0.45, 0.7, -0.1)

    # --- try 3: drink... nose... CHOO
    for k in range(5):
        put(slurp(0.22), A.T_SIP - 0.35 + 0.33 * k, 0.8, 0.1)
    put(bubble_blow(0.3, 350, 1000), 15.95, 0.9, 0.3)
    put(blip(1200, 2400, 0.08, 0.3), A.T_NOSE + 0.05, 0.8, 0.1)   # "fwip" up the nose
    put(sneeze(), A.T_SNEEZE - 0.5, 1.2, 0.0)
    put(splash(0.5, 0.9), A.T_SNEEZE + 0.02, 0.8, 0.2)
    put(giggle(2.0, 1000), 17.45, 1.05, 0.4)
    for k in range(4):                                             # shaking dry
        put(flick(), 18.35 + 0.2 * k, 0.9, -0.3 + 0.2 * k)
    for k in range(6):
        put(blip(1800, 1500, 0.03, 0.15), 17.6 + 0.35 * k, 0.5, -0.2)   # drips

    # --- sulk, crouch
    put(grumble(0.7), 20.3, 1.0, 0.0)
    put(whoosh(0.15, 1500, 5000), 23.2, 0.3, 0.0)                  # tail swish
    put(whoosh(0.15, 1500, 5000), 23.8, 0.3, 0.0)

    # --- the giant bubble
    put(inhale(0.6), 23.55, 1.0, 0.3)
    put(big_blow(1.35), A.T_BLOW, 0.7, 0.3)
    put(yowl(), A.T_LEAP[0] + 0.05, 0.8, -0.1)
    put(whoosh(0.6, 300, 2500), A.T_LEAP[0], 0.7, -0.2)
    put(boing(), A.T_CATCH, 0.7, 0.1)
    put(giggle(1.8, 1150, 10.0), 26.0, 1.0, 0.4)
    put(meow(560, 0.5, 0.6, muffled=True), 28.2, 1.0, 0.1)
    put(meow(500, 0.5, 0.6, muffled=True), 30.3, 1.0, 0.2)
    put(shimmer(3.5), 27.5, 0.5, 0.0)

    # --- bye-bye
    put(bubble_blow(0.2, 600, 1200), A.T_WAVE + 0.2, 0.6, 0.3)
    put(meow(620, 0.55, 0.5, muffled=True), 33.9, 1.0, 0.4)
    put(whoosh(1.5, 150, 1200), 33.5, 0.5, 0.4)                    # breeze at the window
    put(pop(0.6), A.T_POP, 0.9, 0.5)                               # tiny last pop

    full = B.mix[: int(SR * DUR)].copy()
    gain = 0.75 / max(np.percentile(np.abs(full), 99.7), 1e-6)

    def finish(x):
        x = x * gain
        x = np.tanh(x * 1.3) / np.tanh(1.3) * 0.9
        fade = np.minimum(np.arange(len(x)) / (0.05 * SR), 1)[:, None]
        fade = fade * np.minimum((len(x) - np.arange(len(x))) / (0.6 * SR), 1)[:, None]
        return (np.clip(x * fade, -0.98, 0.98) * 32767).astype("<i2")

    for name, x in (("bubble_trouble.wav", full),
                    ("bubble_trouble_music.wav", MUSIC[: int(SR * DUR)])):
        dst = ROOT / "output" / "audio" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(dst), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(finish(x).tobytes())
        print("wrote", dst)


if __name__ == "__main__":
    main()
