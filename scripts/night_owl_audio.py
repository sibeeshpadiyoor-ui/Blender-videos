"""Soundtrack for Wondoodle's "Night Owl": synthesised music and cartoon
sound effects, timed to the beats in animations/night_owl.py.  numpy only.

    python scripts/night_owl_audio.py
        ->  output/audio/night_owl.wav        (the mix)
        ->  output/audio/night_owl_music.wav  (the music bed alone, for the level test)

A new instrument set for this episode: a music box, a soft bassoon and
light brushes playing a sleepy 3/4 lullaby.  The music cuts out dead on
every drum burst and tiptoes back in after it.  Voices are additive
formant synthesis: Hoot's yawn, his huge round "HOOO!", the deflating
sigh and the giant snores; Rat-a-tat chirps and squawks.
"""
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))

import waterhole_ep1_audio as B  # noqa: E402
from waterhole_ep1_audio import SR, band, blip, env, note, noise, put, tt  # noqa: E402
from waterhole_ep2_audio import inhale, whoosh  # noqa: E402
from gnome_alone_audio import add, birds  # noqa: E402
from tiny_roar_audio import pad_step  # noqa: E402

DUR = 36.0
rng = np.random.default_rng(88)
N = len(B.mix)
MBUF = np.zeros_like(B.mix)        # music, gated by the drumming before it is mixed
MUSIC = np.zeros_like(B.mix)


def put_music(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0 or i >= N:
        return
    s = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    MBUF[i:i + len(s), 0] += s * gain * l * 1.41
    MBUF[i:i + len(s), 1] += s * gain * r * 1.41


def ramp(t, t0, t1, a, b):
    return a + (b - a) * np.clip((t - t0) / (t1 - t0), 0, 1)


# ------------------------------------------------------------ instruments

def music_box(f, d=1.4, g=1.0):
    """Plucked steel comb: bright attack, slightly inharmonic, long ring."""
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7) \
        + 0.35 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.15) \
        + 0.15 * np.sin(2 * np.pi * f * 5.43 * t) * np.exp(-t / 0.05) \
        + 0.08 * np.sin(2 * np.pi * f * 7.9 * t) * np.exp(-t / 0.02)
    return s * np.minimum(t / 0.001, 1) * g * 0.25


def bassoon(f, d=0.6, g=1.0, bend=0.0, stacc=False):
    """Soft reedy double-reed: odd-ish harmonics through a low formant."""
    t = tt(d)
    fr = f * (1 + bend * t / d) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t) * np.minimum(t / 0.3, 1))
    ph = 2 * np.pi * np.cumsum(fr) / SR
    s = np.zeros_like(t)
    for k in range(1, 12):
        hz = k * f
        a = np.exp(-((hz - 480) / 350) ** 2) + 0.5 * np.exp(-((hz - 1150) / 300) ** 2) + 0.15 / k
        s += a * np.sin(k * ph)
    a = 0.03 if not stacc else 0.01
    r = 0.12 if not stacc else 0.05
    e = np.minimum(t / a, 1) * np.clip((d - t) / r, 0, 1)
    return s * e * g * 0.12


def brush(g=1.0, d=0.18):
    t = tt(d)
    return band(noise(d), 2500, 9000) * np.sin(np.pi * t / d) ** 1.5 * g * 0.07


def lullaby(t0, t1, bpm, mel, bass, gain, brushes=True, box=1.0):
    """3/4: bassoon on beat 1, music box melody in quavers, brush swirl."""
    beat = 60 / bpm
    e = beat / 2
    i, t = 0, t0
    while t < t1 - 0.05:
        if i % 6 == 0:
            b = bass[(i // 6) % len(bass)]
            if b is not None:
                put_music(bassoon(note(b), beat * 2.6), t, gain, -0.3)
        m = mel[i % len(mel)]
        if m is not None:
            put_music(music_box(note(m), 1.6, box), t, gain, 0.3)
        if brushes and i % 2 == 0:
            put_music(brush(0.9 if i % 6 == 0 else 0.5, beat * 0.9), t, gain, 0.4)
        i += 1
        t += e


def waddle_tune(t0, t1, gain):
    """Staccato bassoon tuba-walk for the shuffle along the branch."""
    seq = [50, 57, 54, 57, 52, 57, 55, 57]
    t, k = t0, 0
    while t < t1:
        put_music(bassoon(note(seq[k % len(seq)]), 0.18, 1.2, stacc=True), t, gain, -0.2)
        if k % 2:
            put_music(music_box(note(seq[k % len(seq)] + 24), 0.5, 0.5), t, gain, 0.3)
        t += 0.2
        k += 1


def build_tension(t0, t1, gain):
    """Repeated bassoon notes climbing and speeding up into the HOOO."""
    t = t0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        n = 45 + int(10 * u)
        put_music(bassoon(note(n), 0.14, 1.0 + 0.8 * u, stacc=True), t, gain, -0.1)
        put_music(music_box(note(n + 24), 0.4, 0.5 + 0.5 * u), t + 0.01, gain, 0.2)
        t += 0.3 - 0.2 * u


def wah_wah(t0, gain):
    """Deflated sad trombone-ish bassoon: wah, wah, wah, waaaah."""
    for k, n in enumerate((55, 54, 53)):
        put_music(bassoon(note(n), 0.42, 1.3, bend=-0.02), t0 + 0.45 * k, gain, 0.0)
    put_music(bassoon(note(52), 1.3, 1.3, bend=-0.05), t0 + 1.35, gain, 0.0)


# ------------------------------------------------------------------ voices

def formant_voice(f0, d, formants, g=1.0, breath=0.05, rough=0.0, att=0.04, rel=0.12):
    """Additive voice: harmonics of f0(t) shaped by (centre, bandwidth, gain)
    formants.  f0 may be an array of len(tt(d)) or a float."""
    t = tt(d)
    f0 = np.atleast_1d(np.asarray(f0, dtype=float))
    f = np.interp(np.linspace(0, 1, len(t)), np.linspace(0, 1, len(f0)), f0) if len(f0) > 1 \
        else np.full(len(t), f0[0])
    if rough:
        f *= 1 + rough * np.sin(2 * np.pi * 27 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.zeros_like(t)
    kmax = int(5000 / max(float(f.min()), 40))
    for k in range(1, min(kmax, 60) + 1):
        a = sum(gn * np.exp(-((k * f - fc) / bw) ** 2) for fc, bw, gn in formants)
        s += a * np.sin(k * ph) / np.sqrt(k)
    s += breath * band(noise(d), 300, 4000)
    e = np.minimum(t / att, 1) * np.clip((d - t) / rel, 0, 1)
    return s * e * g * 0.3


OO = [(320, 120, 1.0), (800, 160, 0.4), (2300, 300, 0.05)]
AW = [(650, 150, 1.0), (1050, 200, 0.7), (2500, 300, 0.1)]
AA = [(800, 160, 1.0), (1250, 200, 0.6), (2600, 300, 0.12)]
MM = [(250, 100, 1.0), (1200, 300, 0.05)]


def yawn(d=1.3):
    t = tt(d)
    f = 260 - 80 * (t / d) + 30 * np.exp(-((t - 0.25) / 0.15) ** 2)
    a = formant_voice(f[: int(0.75 * len(t))], 0.75 * d, AA, 1.0, breath=0.15)
    b = formant_voice(f[int(0.75 * len(t)):], d - 0.75 * d, MM, 0.8, breath=0.05, att=0.02)
    out = np.zeros(len(t))
    out[: len(a)] += a
    out[len(t) - len(b):] += b
    return out


def hooo(d=1.5):
    """The huge round owl HOOO! with a chest octave and forest echo."""
    t = tt(d)
    f = 300 * (1 + 0.08 * np.exp(-t / 0.08)) * (1 - 0.06 * t / d) \
        * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(t / 0.4, 1))
    s = formant_voice(f, d, OO, 1.4, breath=0.08, att=0.03, rel=0.35)
    s += formant_voice(f / 2, d, [(260, 140, 1.0), (520, 200, 0.4)], 0.9, breath=0.0, att=0.05, rel=0.4)
    out = np.zeros(len(s) + int(1.2 * SR))
    out[: len(s)] += s
    for k, (dl, gn) in enumerate(((0.21, 0.35), (0.47, 0.2), (0.8, 0.1))):
        i = int(dl * SR)
        out[i:i + len(s)] += band(s, 200, 2500) * gn
    return out


def sigh(d=1.3):
    """Deflating: air hiss sliding down + a low 'hmmff'."""
    t = tt(d)
    air = band(noise(d), 500, 5000) * np.exp(-t / 0.6) * 0.25
    whistle = np.sin(2 * np.pi * np.cumsum(1400 * (0.4 ** (t / d))) / SR) * np.exp(-t / 0.4) * 0.06
    v = formant_voice(180 - 50 * t / d, d, MM, 0.7, breath=0.1, rel=0.5)
    return air + whistle + v


def snore(d_in=0.9, d_out=0.8):
    """Rumbly rattling inhale, then a big nasal HONK."""
    ti = tt(d_in)
    rattle = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * ti))
    inh = band(noise(d_in), 120, 1400) * rattle * np.minimum(ti / 0.3, 1) * 0.35
    inh += formant_voice(85 + 15 * ti / d_in, d_in, MM, 0.6, breath=0.0, rough=0.08, att=0.3, rel=0.05)
    to = tt(d_out)
    f = 190 * (1 + 0.25 * np.exp(-to / 0.06)) * (1 - 0.15 * to / d_out)
    honk = formant_voice(f, d_out, AW, 1.6, breath=0.1, rough=0.06, att=0.015, rel=0.3)
    honk += formant_voice(f / 2, d_out, [(300, 150, 1.0)], 0.9, att=0.02, rel=0.3)
    honk += band(noise(d_out), 60, 200) * np.exp(-to / 0.2) * 0.6           # chest rumble
    return np.concatenate([inh, honk])


def chirp(n=3, f=2600, g=1.0):
    out = []
    for k in range(n):
        d = 0.07 if k < n - 1 else 0.14
        out.append(blip(f * (1 + 0.1 * k), f * (1.35 + 0.1 * k), d, 0.45 * g))
        out.append(np.zeros(int(0.03 * SR)))
    return np.concatenate(out)


def squawk(d=0.45):
    t = tt(d)
    f = 900 + 900 * np.sin(np.pi * t / d) ** 0.7
    return formant_voice(f, d, [(1800, 400, 1.0), (3200, 500, 0.6)], 1.2, breath=0.25,
                         rough=0.04, att=0.01, rel=0.08)


# ------------------------------------------------------------------ sounds

def knock(f=1150, g=1.0, hollow=True):
    """One woodpecker hit: a sharp tock with a resonant body."""
    d = 0.07
    t = tt(d)
    hit = band(noise(d), 1500, 6000) * np.exp(-t / 0.003) * 0.6
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012)
    body = np.sin(2 * np.pi * (330 if hollow else 520) * t) * np.exp(-t / (0.03 if hollow else 0.015)) * 0.6
    return (hit + tone + body) * g * 0.6


def drum_burst(a, b, hz, hollow, g=1.0):
    k = 0
    while True:
        tk = a + (k + 0.5) / hz
        if tk > b:
            break
        f = rng.uniform(1050, 1250) if hollow else rng.uniform(1500, 1750)
        put(knock(f, g * rng.uniform(0.85, 1.0), hollow), tk, 1.0, 0.25 if hollow else 0.35)
        k += 1


def chips(t0, n=5):
    for _ in range(n):
        put(blip(rng.uniform(3000, 5000), rng.uniform(2000, 3000), 0.02, 0.12),
            t0 + rng.uniform(0.3, 0.9), 1.0, rng.uniform(-0.3, 0.6))


def flutter(d, rate=11, g=1.0):
    t = tt(d)
    s = band(noise(d), 200, 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 2
    return s * np.minimum(t / 0.05, 1) * np.clip((d - t) / 0.08, 0, 1) * g * 0.35


def rustle(d, g=1.0, hi=8000):
    t = tt(d)
    k = max(2, int(d * 25))
    amp = np.interp(np.linspace(0, k - 1, len(t)), np.arange(k), rng.uniform(0, 1, k) ** 2)
    return band(noise(d), 1500, hi) * amp * np.sin(np.pi * t / d) * g * 0.25


def creak(d=1.0, g=1.0):
    """Slow wood creak: a train of clicks whose rate wanders."""
    out = np.zeros(int(d * SR))
    t = 0.0
    while t < d - 0.01:
        u = t / d
        rate = 35 + 45 * np.sin(np.pi * u)
        c = band(noise(0.006), 300, 1800) * np.exp(-tt(0.006) / 0.0015)
        i = int(t * SR)
        out[i:i + len(c)] += c[: len(out) - i] * np.sin(np.pi * u)
        t += 1 / rate
    return out * g * 0.8


def twitch_boing(f=900):
    d = 0.25
    t = tt(d)
    fr = f * (1 + 0.3 * np.sin(2 * np.pi * 18 * t) * np.exp(-t / 0.08))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.08) * 0.35


def grip():
    return add(knock(900, 0.6), band(noise(0.05), 2000, 7000) * env(0.05, 0.001, 0.01) * 0.2)


# ------------------------------------------------------------------ music data

# D major lullaby, 3/4 in quavers (6 per bar)
MEL_L = [74, None, 73, None, 71, None, 69, None, None, None, 66, None,
         67, None, 69, None, 71, None, 69, None, None, None, None, None,
         74, None, 76, None, 74, None, 73, None, 71, None, 69, None,
         71, None, 69, None, 66, None, 62, None, None, None, None, None]
BASS_L = [38, 43, 45, 38, 38, 43, 45, 38]
# hopeful: same tune, a fifth up, lighter
MEL_H = [m + 7 if m else None for m in MEL_L]
# slow sleep version (half the notes)
MEL_Z = [74, None, None, None, 71, None, 69, None, None, None, None, None,
         67, None, None, None, 66, None, 62, None, None, None, None, None]


def drum_gate():
    """1 normally; the music cuts dead on each drum burst, eases back after."""
    from animations import night_owl as A
    t = np.arange(N) / SR
    g = np.ones(N)
    for a, b in A.DRUMS:
        down = np.clip((t - (a - 0.03)) / 0.03, 0, 1)
        up = np.clip((t - (b + 0.25)) / 0.6, 0, 1)
        g *= 1 - down * (1 - up)
    return g


def main():
    from animations import night_owl as A

    birds(DUR)
    put(B.wind(DUR) * 0.25, 0, 0.6)

    # --- music (kept well under the effects)
    G = 0.2
    lullaby(0.2, A.T_DRUM1[0], 76, MEL_L, BASS_L, G)
    lullaby(A.T_DRUM1[0], A.T_MUFFS[0], 76, MEL_L[12:] + MEL_L[:12], BASS_L, G * 0.9)
    lullaby(A.T_MUFFS[0], A.T_MOVE[0], 84, MEL_H, BASS_L, G * 0.8, brushes=False)
    waddle_tune(A.T_MOVE[0] + A.HOP_S, 15.3, G)
    lullaby(15.4, A.T_PUFF[0], 76, MEL_L, BASS_L, G * 0.85)
    build_tension(A.T_PUFF[0] + 0.1, A.T_HOOO - 0.1, G)
    wah_wah(A.T_DROOP - 0.1, G * 1.1)
    lullaby(A.T_SLEEP - 0.4, 35.0, 60, MEL_Z, BASS_L, G * 0.8, brushes=False, box=0.9)
    for k, n in enumerate((62, 66, 69, 74)):                          # the button
        put_music(music_box(note(n), 1.6, 0.9), 35.0 + k * 0.08, G * 1.3, 0.1)

    m = MBUF * drum_gate()[:, None]
    B.mix += m
    MUSIC[:] = m

    # --- settling in, the yawn
    put(rustle(1.6, 0.6, 6000), 0.6, 0.6, -0.1)
    put(yawn(1.3), A.T_YAWN, 0.9, 0.0)
    put(rustle(0.8, 0.5, 5000), 2.3, 0.5, 0.0)                        # fluffing up

    # --- Rat-a-tat flies in
    put(flutter(A.T_LAND - A.T_FLY_IN[0], 12), A.T_FLY_IN[0], 0.8, 0.6)
    put(grip(), A.T_LAND, 1.0, 0.4)
    put(chirp(3), A.T_LAND + 0.15, 0.7, 0.5)

    # --- drumming
    for a, b in A.DRUMS:
        on_trunk = a < A.T_HOP[0]
        loud = 1.15 if 9 < a < 12.5 else 1.0                          # through the earmuffs: louder
        drum_burst(a, b, A.DRUM_HZ, on_trunk, loud)
        chips(a, 5 if b - a > 0.5 else 3)
    put(blip(700, 1500, 0.12, 0.3), 4.5, 0.8, 0.0)                    # eyes pop open
    put(blip(700, 1500, 0.12, 0.3), 16.75, 0.8, 0.0)

    # --- leaf earmuffs
    put(rustle(0.5, 1.0), 7.9, 0.9, -0.1)
    for k in range(6):                                                # flapping in the din
        put(rustle(0.1, 0.8, 6000), A.T_MUFF_OFF - 0.6 + 0.1 * k, 0.8, 0.0)
    put(whoosh(0.5, 600, 4000), A.T_MUFF_OFF, 0.7, 0.2)
    put(rustle(1.5, 0.6), A.T_MUFF_OFF + 0.1, 0.6, 0.3)

    # --- moving out along the branch
    put(flutter(A.HOP_S, 7, 1.3), A.T_MOVE[0], 1.0, 0.2)
    put(add(pad_step(), pad_step()), A.T_MOVE[0] + A.HOP_S, 1.0, 0.2)
    t = A.T_MOVE[0] + A.HOP_S + 0.1
    while t < 15.3:
        put(pad_step(), t, 0.8, 0.3)
        t += 0.2
    put(flutter(A.T_HOP[1] - A.T_HOP[0], 13), A.T_HOP[0], 0.8, 0.5)
    put(grip(), A.T_HOP[1], 0.9, 0.5)
    put(chirp(2, 2800), A.T_HOP[1] + 0.05, 0.6, 0.5)

    # --- puff, HOOO, reply
    put(inhale(1.3), A.T_PUFF[0] + 0.05, 0.9, 0.1)
    put(rustle(1.3, 0.8, 5000), A.T_PUFF[0] + 0.1, 0.6, 0.1)          # feathers fluffing out
    put(hooo(1.5), A.T_HOOO - 0.05, 0.6, 0.1)
    put(rustle(0.4, 0.8), A.T_HOOO, 0.7, 0.6)                          # leaves blown back
    put(chirp(4, 2500, 1.1), 22.25, 0.8, 0.5)                          # "chirrup!" cheerful reply

    # --- deflate, droop, sleep
    put(sigh(1.4), A.T_DROOP - 0.05, 1.0, 0.0)
    put(rustle(1.0, 0.4, 5000), 25.6, 0.5, 0.0)

    # --- snores
    for k, sn in enumerate(A.T_SNORES):
        put(snore(), sn - 0.9, 1.0 + 0.1 * k, 0.0)
        put(creak(1.1, 0.9), sn + 0.05, 0.8, -0.2)
        put(rustle(2.5, 0.7), sn + 0.2, 0.6, 0.3)                     # leaves falling
        put(B.thump(0.5), sn, 0.6, 0.0)
    put(squawk(), A.T_SNORES[0] + 0.05, 0.9, 0.5)
    put(flutter(A.T_RECLING - A.T_SNORES[0] - 0.6, 14, 0.9), A.T_SNORES[0] + 0.6, 0.8, 0.4)
    put(grip(), A.T_RECLING, 1.0, 0.3)
    for sn in A.T_SNORES[1:]:
        put(squawk(0.25), sn + 0.05, 0.6, 0.4)                        # "eep!"
    for k, tw in enumerate(A.RAT_TWITCH):
        put(twitch_boing(850 + 60 * (k % 3)), tw, 0.6, 0.4)

    full = B.mix[: int(SR * DUR)].copy()
    gain = 0.75 / max(np.percentile(np.abs(full), 99.7), 1e-6)

    def finish(x):
        x = x * gain
        x = np.tanh(x * 1.3) / np.tanh(1.3) * 0.9
        fade = np.minimum(np.arange(len(x)) / (0.05 * SR), 1)[:, None]
        fade = fade * np.minimum((len(x) - np.arange(len(x))) / (0.6 * SR), 1)[:, None]
        return (np.clip(x * fade, -0.98, 0.98) * 32767).astype("<i2")

    for name, x in (("night_owl.wav", full),
                    ("night_owl_music.wav", MUSIC[: int(SR * DUR)])):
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
