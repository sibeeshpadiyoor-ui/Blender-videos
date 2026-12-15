"""Wondoodle animated intro (3 s): Play Buddy pops in with a squash-and-stretch
bounce and a sparkle burst, "wondoodle" pops in letter by letter, the tagline
slides up, and Buddy blinks and winks. Synthesised sound effects included.

Writes OUT/wondoodle_intro_vertical.mp4 (1080x1920) and
OUT/wondoodle_intro_horizontal.mp4 (1920x1080).

    python scripts/wondoodle_intro.py [outdir]
"""
import math
import os
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wondoodle_logo as L  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "branding/wondoodle/intro"
FPS = 30
SECONDS = 3.0
SR = 44100
TAGLINE = "Animated shorts that make you laugh & think"
WORD = "wondoodle"

T_POP = 0.12          # Buddy starts popping in
T_LAND = 0.45         # biggest overshoot / squash
T_WORD = 1.0          # first letter
STAGGER = 0.065
T_TAG = 1.75
BLINK = (1.42, 1.54)
WINK = (2.30, 2.80)


# ------------------------------------------------------------------ easing

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_back(u, s=2.0):
    u = clamp(u) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def ease_out(u):
    return 1 - (1 - clamp(u)) ** 3


def place(canvas, sprite, cx, cy, sx=1.0, sy=1.0, angle=0.0, alpha=1.0):
    if sx <= 0.01 or sy <= 0.01 or alpha <= 0.003:
        return
    w, h = max(1, int(sprite.width * sx)), max(1, int(sprite.height * sy))
    im = sprite.resize((w, h), Image.BICUBIC)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.split()[3].point(lambda p: int(p * alpha))
        im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def star_sprite(size, color):
    n = size * 4
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    L.star(ImageDraw.Draw(im), n / 2, n / 2, n * 0.48, color)
    return im.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------ layout

class Layout:
    def __init__(self, w, h, vertical):
        self.w, self.h = w, h
        if vertical:
            self.buddy_c, self.buddy_size = (w * 0.5, h * 0.40), 660
            self.word_y, self.word_px = h * 0.615, 165
            self.tag_y, self.tag_px = h * 0.695, 40
        else:
            self.buddy_c, self.buddy_size = (w * 0.5, h * 0.36), 470
            self.word_y, self.word_px = h * 0.70, 150
            self.tag_y, self.tag_px = h * 0.83, 42


def build_assets(lay):
    a = {}
    bg = L.radial((lay.w, lay.h), L.VIOLET_IN, L.VIOLET_OUT,
                  center=(0.5, lay.buddy_c[1] / lay.h), reach=1.0)
    glow = Image.new("L", (lay.w, lay.h), 0)
    r = lay.buddy_size * 0.62
    cx, cy = lay.buddy_c
    ImageDraw.Draw(glow).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    a["bg"] = bg
    a["glow"] = glow.filter(ImageFilter.GaussianBlur(lay.buddy_size * 0.18))
    for e in ("open", "closed", "wink"):
        a["buddy_" + e] = L.with_shadow(L.buddy(lay.buddy_size, tilt=0, eyes=e), (15, 5, 40), alpha=0.4)
    font = ImageFont.truetype(L.BLACK, lay.word_px)
    letters, x = [], 0
    total = font.getlength(WORD)
    asc = font.getbbox(WORD)
    for i, ch in enumerate(WORD):
        adv = font.getlength(WORD[:i + 1]) - font.getlength(WORD[:i])
        cw = int(adv + lay.word_px * 0.3)
        chh = int(lay.word_px * 1.4)
        im = Image.new("RGBA", (cw, chh), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((cw / 2 - adv / 2, chh / 2 - (asc[1] + asc[3]) / 2), ch, font=font,
                                fill=(255, 255, 255))
        letters.append((im, lay.w / 2 - total / 2 + x + adv / 2))
        x += adv
    a["letters"] = letters
    a["word_right"] = lay.w / 2 + total / 2
    a["word_top"] = lay.word_y + (asc[1] - (asc[1] + asc[3]) / 2)
    tf = ImageFont.truetype(L.BLACK, lay.tag_px)
    while tf.getlength(TAGLINE) > lay.w * 0.88:
        tf = ImageFont.truetype(L.BLACK, tf.size - 2)
    tb = tf.getbbox(TAGLINE)
    tag = Image.new("RGBA", (tb[2] - tb[0] + 20, tb[3] - tb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(tag).text((10 - tb[0], 10 - tb[1]), TAGLINE, font=tf, fill=(225, 210, 255))
    a["tag"] = tag
    s = int(lay.buddy_size * 0.09)
    a["stars"] = {c: star_sprite(s, c) for c in (L.GOLD, L.PINK, L.MINT, L.ORANGE)}
    return a


def frame(t, lay, a):
    img = a["bg"].copy()
    cx, cy = lay.buddy_c
    S = lay.buddy_size

    # background glow swells in with Buddy
    g = ease_out((t - T_POP) / 0.6)
    if g > 0:
        L.tint(img, a["glow"], (255, 120, 150), 0.38 * g)

    # sparkle burst from behind Buddy
    if T_LAND - 0.05 < t < 1.5:
        u = (t - (T_LAND - 0.05)) / 1.0
        cols = [L.GOLD, L.PINK, L.MINT, L.ORANGE]
        for i in range(12):
            ang = i / 12 * 2 * math.pi + 0.3
            dist = S * (0.25 + 0.55 * ease_out(u)) * (1.0 if i % 2 else 0.8)
            sc = math.sin(math.pi * clamp(u * 1.1)) * (1.0 if i % 2 else 0.7)
            place(img, a["stars"][cols[i % 4]], cx + dist * math.cos(ang), cy + dist * math.sin(ang),
                  sc, sc, angle=u * 90, alpha=clamp(1.3 - u))

    # twinkling resting sparkles
    for (fx, fy, k, delay) in [(0.42, -0.36, 1.0, 1.05), (0.56, -0.18, 0.55, 1.2), (-0.45, 0.38, 0.7, 1.3)]:
        u = (t - delay) / 0.35
        if u > 0:
            sc = ease_out_back(u, 3) * k * (1 + 0.12 * math.sin(2 * math.pi * 1.6 * (t - delay)))
            place(img, a["stars"][L.GOLD], cx + fx * S, cy + fy * S, sc, sc, angle=8 * math.sin(3 * t))

    # Buddy: pop, squash-and-stretch, idle bob
    if t >= T_POP:
        u = (t - T_POP) / (T_LAND + 0.15 - T_POP)
        s = ease_out_back(u, 2.4)
        ang = -7 - 45 * (1 - ease_out(u))
        y = cy + S * 0.18 * (1 - ease_out(u))
        k = 0.0
        if t > T_LAND:
            dt = t - T_LAND
            k = math.exp(-5.5 * dt) * math.sin(2 * math.pi * 3.2 * dt)
        sx, sy = s * (1 + 0.13 * k), s * (1 - 0.13 * k)
        if t > 1.0:
            y += S * 0.015 * math.sin(2 * math.pi * 0.8 * (t - 1.0))
            ang += 2.5 * math.sin(2 * math.pi * 0.8 * (t - 1.0) + 0.6)
        eyes = "open"
        if BLINK[0] <= t < BLINK[1]:
            eyes = "closed"
        elif WINK[0] <= t < WINK[1]:
            eyes = "wink"
        # small happy hop on the wink
        if WINK[0] <= t < WINK[0] + 0.3:
            hop = math.sin(math.pi * (t - WINK[0]) / 0.3)
            y -= S * 0.04 * hop
            sy *= 1 + 0.04 * hop
        place(img, a["buddy_" + eyes], cx, y + S * 0.5 * (1 - sy) * 0, sx, sy, angle=ang)

    # letters pop in one by one
    for i, (im, x) in enumerate(a["letters"]):
        u = (t - (T_WORD + i * STAGGER)) / 0.32
        if u > 0:
            s = ease_out_back(u, 2.6)
            place(img, im, x, lay.word_y + lay.word_px * 0.25 * (1 - ease_out(u)), s, s,
                  alpha=clamp(u * 3))
    u = (t - (T_WORD + len(WORD) * STAGGER + 0.05)) / 0.35
    if u > 0:
        sc = ease_out_back(u, 3) * 0.75
        place(img, a["stars"][L.GOLD], a["word_right"] + lay.word_px * 0.18,
              a["word_top"] - lay.word_px * 0.05, sc, sc, angle=(1 - clamp(u)) * 120)

    # tagline slides up
    u = (t - T_TAG) / 0.4
    if u > 0:
        place(img, a["tag"], lay.w / 2, lay.tag_y + 25 * (1 - ease_out(u)), alpha=ease_out(u))

    # fade in from black at the very start
    if t < 0.12:
        dark = Image.new("RGBA", img.size, (8, 4, 20, int(255 * (1 - t / 0.12))))
        img.alpha_composite(dark)
    return img.convert("RGB")


# ------------------------------------------------------------------ sound

def tone(freq, dur, decay, partials=((1, 1.0),), sr=SR):
    t = np.arange(int(dur * sr)) / sr
    f = freq(t) if callable(freq) else np.full_like(t, freq)
    phase = 2 * np.pi * np.cumsum(f) / sr
    out = sum(a * np.sin(p * phase) for p, a in partials)
    return out * np.exp(-t * decay) * np.minimum(1, t * 400)


def add(buf, sig, at, gain):
    i = int(at * SR)
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain


def lowpass_noise(n, width, rng):
    k = np.hanning(width)
    return np.convolve(rng.normal(0, 1, n), k / k.sum(), mode="same")


def soundtrack(path):
    rng = np.random.default_rng(2)
    n = int(SECONDS * SR)
    L_, R_ = np.zeros(n), np.zeros(n)
    mono = np.zeros(n)

    # whoosh as Buddy flies in
    w = lowpass_noise(int(0.45 * SR), 12, rng)
    env = np.sin(np.linspace(0, np.pi, len(w))) ** 2
    add(mono, w * env, 0.03, 0.9)
    # pop + boing on the landing
    add(mono, tone(lambda t: 900 * np.exp(-t * 25) + 180, 0.12, 30), T_LAND - 0.06, 0.8)
    add(mono, tone(lambda t: 240 * (1 + 0.28 * np.exp(-t * 5) * np.sin(2 * np.pi * 11 * t)), 0.6, 6,
                   ((1, 1.0), (2, 0.25))), T_LAND - 0.02, 0.45)
    # sparkle chime arpeggio
    bell = ((1, 1.0), (2.76, 0.35), (5.4, 0.12))
    for i, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]):
        s = tone(f, 1.0, 5, bell)
        pan = (i - 1.5) / 2
        add(L_, s, T_LAND + 0.03 + i * 0.05, 0.18 * (1 - pan * 0.6))
        add(R_, s, T_LAND + 0.03 + i * 0.05, 0.18 * (1 + pan * 0.6))
    # letter plucks, rising pentatonic
    for i, f in enumerate([523.3, 587.3, 659.3, 784.0, 880.0, 1046.5, 1174.7]):
        s = tone(f, 0.35, 14, ((1, 1.0), (2, 0.4), (3, 0.15)))
        add(mono, s, T_WORD + i * STAGGER + 0.05, 0.22)
    add(mono, tone(2349.3, 0.8, 6, bell), T_WORD + len(WORD) * STAGGER + 0.1, 0.16)
    # blink tick and wink bling
    add(mono, tone(1800, 0.03, 120), BLINK[0], 0.12)
    for i, f in enumerate([1568.0, 2093.0, 2637.0]):
        add(mono, tone(f, 0.9, 5, bell), WINK[0] + 0.02 + i * 0.045, 0.15)
    # warm pad under the wordmark
    t = np.arange(n) / SR
    pad = np.zeros(n)
    for f in (261.6, 329.6, 392.0, 587.3):
        for det in (-0.6, 0.6):
            pad += np.sin(2 * np.pi * (f + det) * t) + 0.3 * np.sin(4 * np.pi * (f + det) * t)
    penv = np.clip((t - 0.9) / 0.5, 0, 1) * np.clip((SECONDS - t) / 0.6, 0, 1)
    mono += pad * penv * 0.025
    L_ += mono
    R_ += mono
    st = np.stack([L_, R_], 1)
    st = np.tanh(st / np.abs(st).max() * 1.4) / np.tanh(1.4) * 0.89
    fade = np.clip((SECONDS - t) / 0.08, 0, 1)[:, None]
    st *= fade
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((st * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ main

def render(name, w, h, vertical, wav):
    lay = Layout(w, h, vertical)
    assets = build_assets(lay)
    tmp = tempfile.mkdtemp(prefix="wondoodle_")
    try:
        nf = int(SECONDS * FPS)
        for f in range(nf):
            frame(f / FPS, lay, assets).save(os.path.join(tmp, f"f_{f:04d}.png"))
        out = os.path.join(OUT, name)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                        "-i", os.path.join(tmp, "f_%04d.png"), "-i", wav,
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                       check=True)
        frame(2.6, lay, assets).save(os.path.join(OUT, name.replace(".mp4", "_still.png")))
    finally:
        shutil.rmtree(tmp)


def main():
    os.makedirs(OUT, exist_ok=True)
    wav = os.path.join(OUT, "wondoodle_intro.wav")
    soundtrack(wav)
    render("wondoodle_intro_vertical.mp4", 1080, 1920, True, wav)
    render("wondoodle_intro_horizontal.mp4", 1920, 1080, False, wav)


if __name__ == "__main__":
    main()
