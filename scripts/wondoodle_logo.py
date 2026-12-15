"""Wondoodle brand kit: the "Play Buddy" mark (a play button with a happy face).

Writes, into OUT:
    wondoodle_profile.png              1080x1080 profile picture (violet)
    wondoodle_profile_cream.png        1080x1080 alternative on cream
    wondoodle_icon_transparent.png     1080x1080, mark only
    wondoodle_logo_light.png           horizontal logo on cream
    wondoodle_logo_dark.png            horizontal logo on violet
    wondoodle_youtube_banner.png       2560x1440, logo inside YouTube's safe area
    wondoodle_preview.png              profile picture in Instagram's circle

    python scripts/wondoodle_logo.py [outdir]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "branding/wondoodle"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
SS = 4

CREAM = (255, 244, 228)
INK = (30, 20, 52)
ORANGE = (255, 170, 70)
PINK = (255, 64, 122)
MAGENTA = (200, 30, 110)
VIOLET_IN = (112, 64, 214)
VIOLET_OUT = (38, 18, 92)
GOLD = (255, 214, 102)
MINT = (110, 225, 205)


# ------------------------------------------------------------------ helpers

def solid(n, color, alpha=255):
    return Image.new("RGBA", (n, n) if isinstance(n, int) else n, tuple(color) + (alpha,))


def linear(size, c0, c1, angle=45):
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = math.radians(angle)
    t = (x / w - 0.5) * math.cos(a) + (y / h - 0.5) * math.sin(a)
    t = np.clip(t / (abs(math.cos(a)) * 0.5 + abs(math.sin(a)) * 0.5) * 0.5 + 0.5, 0, 1)[..., None]
    arr = np.array(c0) * (1 - t) + np.array(c1) * t
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def radial(size, c_in, c_out, center=(0.5, 0.45), reach=0.75):
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x / w - center[0]) * w / h) ** 2 + (y / h - center[1]) ** 2) / reach
    t = np.clip(d, 0, 1)[..., None] ** 1.3
    arr = np.array(c_in) * (1 - t) + np.array(c_out) * t
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")


def rounded(mask, r):
    return mask.filter(ImageFilter.GaussianBlur(r)).point(lambda p: 255 if p > 127 else 0)


def tint(img, mask, color, alpha=1.0):
    layer = solid(img.size, color, 0)
    layer.putalpha(mask.point(lambda p: int(p * alpha)))
    img.alpha_composite(layer)


def star(d, x, y, s, color):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        r = s if i % 2 == 0 else s * 0.3
        pts.append((x + r * math.cos(a), y + r * math.sin(a)))
    d.polygon(pts, fill=color)


# ------------------------------------------------------------------ the mark

def buddy(size, tilt=-7, eyes="open"):
    """Play Buddy on a transparent canvas, drawn at 4x then downsampled.

    eyes: "open", "closed" (both shut, happy arcs) or "wink" (right eye shut).
    """
    n = size * SS
    c = n / 2
    img = solid(n, (0, 0, 0), 0)

    # body: a soft, squishy play triangle
    s = n * 0.36
    ox = n * 0.035
    tri = [(c - s * 0.80 + ox, c - s), (c - s * 0.80 + ox, c + s), (c + s * 0.98 + ox, c)]
    body = Image.new("L", (n, n), 0)
    ImageDraw.Draw(body).polygon(tri, fill=255)
    body = rounded(body, n * 0.04)
    img.paste(linear((n, n), ORANGE, PINK, angle=55), (0, 0), body)

    # darker rim along the bottom-right for volume
    up = ImageChops.offset(body, int(-n * 0.035), int(-n * 0.045))
    rim = ImageChops.subtract(body, up).filter(ImageFilter.GaussianBlur(n * 0.02))
    rim = ImageChops.multiply(rim, body)
    tint(img, rim, MAGENTA, 0.55)

    # cartoon shine on the upper-left
    d = ImageDraw.Draw(img)
    sx = tri[0][0] + n * 0.075
    shine = Image.new("L", (n, n), 0)
    sd = ImageDraw.Draw(shine)
    w = n * 0.034
    sd.rounded_rectangle((sx - w / 2, c - s * 0.62, sx + w / 2, c - s * 0.20), radius=w / 2, fill=255)
    sd.ellipse((sx - w / 2, c - s * 0.10, sx + w / 2, c - s * 0.10 + w), fill=255)
    tint(img, ImageChops.multiply(shine, body), (255, 255, 255), 0.75)

    # eyes
    def eye(cx, cy, r):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255))
        pr = r * 0.60
        px, py = cx + r * 0.22, cy + r * 0.08
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
        h1 = pr * 0.40
        d.ellipse((px - pr * 0.30 - h1, py - pr * 0.32 - h1, px - pr * 0.30 + h1, py - pr * 0.32 + h1),
                  fill=(255, 255, 255))
        h2 = pr * 0.16
        d.ellipse((px + pr * 0.35 - h2, py + pr * 0.32 - h2, px + pr * 0.35 + h2, py + pr * 0.32 + h2),
                  fill=(255, 255, 255))

    fx = c + n * 0.005              # face centre
    er = n * 0.066
    def shut(cx, cy, r):
        w = int(n * 0.022)
        box = (cx - r * 0.85, cy - r * 0.55, cx + r * 0.85, cy + r * 0.95)
        d.arc(box, 200, 340, fill=INK, width=w)
        for a in (200, 340):
            ex = (box[0] + box[2]) / 2 + ((box[2] - box[0]) / 2 - w / 2) * math.cos(math.radians(a))
            ey = (box[1] + box[3]) / 2 + ((box[3] - box[1]) / 2 - w / 2) * math.sin(math.radians(a))
            d.ellipse((ex - w / 2, ey - w / 2, ex + w / 2, ey + w / 2), fill=INK)

    left = eye if eyes == "open" or eyes == "wink" else shut
    right = eye if eyes == "open" else shut
    left(fx - n * 0.082, c - n * 0.07, er)
    right(fx + n * 0.082, c - n * 0.07, er)

    # rosy cheeks
    cheeks = Image.new("L", (n, n), 0)
    cd = ImageDraw.Draw(cheeks)
    for bx in (fx - n * 0.135, fx + n * 0.135):
        cd.ellipse((bx - n * 0.038, c + n * 0.015, bx + n * 0.038, c + n * 0.050), fill=255)
    cheeks = ImageChops.multiply(cheeks.filter(ImageFilter.GaussianBlur(n * 0.008)), body)
    tint(img, cheeks, (255, 140, 170), 0.65)

    # open happy mouth with a tongue
    mw, mh = n * 0.062, n * 0.060
    my = c + n * 0.005
    mouth = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mouth).pieslice((fx - mw, my - mh, fx + mw, my + mh), 0, 180, fill=255)
    mouth = rounded(mouth, n * 0.006)
    tint(img, mouth, INK)
    tongue = Image.new("L", (n, n), 0)
    ImageDraw.Draw(tongue).ellipse((fx - mw * 0.62, my + mh * 0.38, fx + mw * 0.62, my + mh * 1.25), fill=255)
    tint(img, ImageChops.multiply(tongue, mouth), (255, 110, 130))

    img = img.rotate(tilt, resample=Image.BICUBIC, center=(c, c))
    return img.resize((size, size), Image.LANCZOS)


def with_shadow(mark, color, offset=(0.015, 0.035), blur=0.025, alpha=0.45):
    n = mark.width
    a = mark.split()[3]
    sh = solid(n, color, 0)
    sh.putalpha(a.point(lambda p: int(p * alpha)).filter(ImageFilter.GaussianBlur(n * blur)))
    out = solid(n, (0, 0, 0), 0)
    out.alpha_composite(sh, (int(n * offset[0]), int(n * offset[1])))
    out.alpha_composite(mark)
    return out


def sparkles(img, spots, color=GOLD):
    d = ImageDraw.Draw(img)
    for x, y, s in spots:
        star(d, x * img.width, y * img.height, s * img.width, color)


def profile(bg="violet"):
    S = 1080
    if bg == "violet":
        img = radial((S, S), VIOLET_IN, VIOLET_OUT)
        glow = Image.new("L", (S, S), 0)
        ImageDraw.Draw(glow).ellipse((S * 0.22, S * 0.20, S * 0.80, S * 0.78), fill=255)
        tint(img, glow.filter(ImageFilter.GaussianBlur(S * 0.09)), (255, 120, 150), 0.35)
        shadow = (15, 5, 40)
    else:
        img = radial((S, S), (255, 250, 238), (255, 226, 196))
        shadow = (190, 110, 90)
    mark = with_shadow(buddy(int(S * 0.86)), shadow)
    img.alpha_composite(mark, ((S - mark.width) // 2, (S - mark.height) // 2 + 10))
    sparkles(img, [(0.80, 0.24, 0.045), (0.86, 0.36, 0.022), (0.20, 0.74, 0.030)],
             GOLD if bg == "violet" else PINK)
    return img


# ------------------------------------------------------------------ logos

def horizontal(bg, text_color, h=700, sparkle=GOLD):
    mark = with_shadow(buddy(int(h * 0.95)), (15, 5, 40) if bg is VIOLET_OUT else (190, 110, 90),
                       alpha=0.35)
    font = ImageFont.truetype(BLACK, int(h * 0.36))
    tb = font.getbbox("wondoodle")
    tw = tb[2] - tb[0]
    pad = int(h * 0.10)
    w = pad * 2 + mark.width + tw - int(h * 0.08)
    if bg is VIOLET_OUT:
        img = radial((w, h), VIOLET_IN, VIOLET_OUT, center=(0.3, 0.5), reach=1.2)
    else:
        img = solid((w, h), bg)
    img.alpha_composite(mark, (pad - int(h * 0.05), (h - mark.height) // 2))
    d = ImageDraw.Draw(img)
    tx = pad + mark.width - int(h * 0.13) - tb[0]
    ty = (h - (tb[3] - tb[1])) // 2 - tb[1]
    d.text((tx, ty), "wondoodle", font=font, fill=text_color)
    # sparkle dotting the "i"
    ib = font.getbbox("an")
    star(d, tx + tb[2] + h * 0.05, ty + tb[1] - h * 0.02, h * 0.055, sparkle)
    return img


def banner():
    W, H = 2560, 1440
    img = radial((W, H), VIOLET_IN, VIOLET_OUT, center=(0.5, 0.5), reach=0.9)
    rng = random.Random(4)
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        if abs(x - W / 2) < 860 and abs(y - H / 2) < 280:
            continue
        r = rng.uniform(6, 22)
        col = rng.choice([ORANGE, PINK, GOLD, MINT])
        if rng.random() < 0.3:
            star(d, x, y, r * 1.8, col)
        else:
            d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    logo = horizontal_transparent(400)
    img.alpha_composite(logo, ((W - logo.width) // 2, H // 2 - logo.height // 2 - 55))
    f = ImageFont.truetype(BLACK, 50)
    t = "Animated shorts that make you laugh & think"
    b = f.getbbox(t)
    ImageDraw.Draw(img).text(((W - (b[2] - b[0])) // 2 - b[0], H // 2 + 140), t, font=f,
                             fill=(225, 210, 255))
    return img


def horizontal_transparent(h):
    """White wordmark + mark on a transparent canvas (for dark backgrounds)."""
    mark = with_shadow(buddy(int(h * 0.95)), (15, 5, 40), alpha=0.35)
    font = ImageFont.truetype(BLACK, int(h * 0.36))
    tb = font.getbbox("wondoodle")
    pad = int(h * 0.10)
    w = pad * 2 + mark.width + (tb[2] - tb[0]) - int(h * 0.08)
    img = solid((w, h), (0, 0, 0), 0)
    img.alpha_composite(mark, (pad - int(h * 0.05), (h - mark.height) // 2))
    d = ImageDraw.Draw(img)
    tx = pad + mark.width - int(h * 0.13) - tb[0]
    ty = (h - (tb[3] - tb[1])) // 2 - tb[1]
    d.text((tx, ty), "wondoodle", font=font, fill=(255, 255, 255))
    ib = font.getbbox("an")
    star(d, tx + tb[2] + h * 0.05, ty + tb[1] - h * 0.02, h * 0.055, GOLD)
    return img


def circle(img, size):
    im = img.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    out = solid(size, (0, 0, 0), 0)
    out.paste(im, (0, 0), m.resize((size, size), Image.LANCZOS))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    p = profile("violet")
    p.convert("RGB").save(os.path.join(OUT, "wondoodle_profile.png"))
    pc = profile("cream")
    pc.convert("RGB").save(os.path.join(OUT, "wondoodle_profile_cream.png"))
    buddy(1080).save(os.path.join(OUT, "wondoodle_icon_transparent.png"))
    horizontal(CREAM, INK, sparkle=PINK).convert("RGB").save(os.path.join(OUT, "wondoodle_logo_light.png"))
    horizontal(VIOLET_OUT, (255, 255, 255)).convert("RGB").save(os.path.join(OUT, "wondoodle_logo_dark.png"))
    banner().convert("RGB").save(os.path.join(OUT, "wondoodle_youtube_banner.png"))
    sheet = solid((1000, 440), (16, 18, 24))
    x = 40
    for im in (p, pc):
        sheet.alpha_composite(circle(im, 300), (x, 40))
        sheet.alpha_composite(circle(im, 110), (x + 95, 360 - 20))
        x += 340
    sheet.alpha_composite(circle(p, 56), (760, 60))
    sheet.alpha_composite(circle(pc, 56), (840, 60))
    sheet.convert("RGB").save(os.path.join(OUT, "wondoodle_preview.png"))


if __name__ == "__main__":
    main()
