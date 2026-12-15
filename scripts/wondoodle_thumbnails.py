"""Wondoodle thumbnails: a video frame plus big outlined text, an episode
badge and the Wondoodle logo.

    python scripts/wondoodle_thumbnails.py frame.png out.png "ONE SIP?!" \
        [--badge "EP 1"] [--vertical] [--text-y 0.10] [--tilt -4] [--color yellow]

YouTube thumbnails are 1280x720; vertical covers (Shorts/Reels) are 1080x1920.
"""
import argparse
import math
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import wondoodle_logo as L  # noqa: E402

COLORS = {"yellow": (255, 214, 64), "white": (255, 255, 255), "pink": (255, 92, 150),
          "mint": (120, 235, 200)}


def cover(img, w, h, focus=(0.5, 0.5)):
    """Scale to fill w x h and crop around the focus point."""
    s = max(w / img.width, h / img.height)
    im = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
    x = int(min(max(focus[0] * im.width - w / 2, 0), im.width - w))
    y = int(min(max(focus[1] * im.height - h / 2, 0), im.height - h))
    return im.crop((x, y, x + w, y + h))


def outlined_text(text, size, fill, max_w):
    """Text with a thick dark outline and a drop shadow on a transparent layer."""
    font = ImageFont.truetype(L.BLACK, size)
    lines = text.split("\n")
    while max(font.getlength(ln) for ln in lines) > max_w and size > 40:
        size -= 4
        font = ImageFont.truetype(L.BLACK, size)
    stroke = max(6, size // 9)
    lh = int(size * 1.05)
    w = int(max(font.getlength(ln) for ln in lines)) + stroke * 4
    h = lh * len(lines) + stroke * 4 + size // 4
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i, ln in enumerate(lines):
        x = (w - font.getlength(ln)) / 2
        d.text((x, stroke * 2 + i * lh), ln, font=font, fill=fill,
               stroke_width=stroke, stroke_fill=(30, 14, 50))
    shadow = Image.new("RGBA", layer.size, (20, 8, 40, 0))
    shadow.putalpha(layer.split()[3].point(lambda p: int(p * 0.6)).filter(
        ImageFilter.GaussianBlur(size // 14)))
    out = Image.new("RGBA", (w + size // 10, h + size // 10), (0, 0, 0, 0))
    out.alpha_composite(shadow, (size // 12, size // 10))
    out.alpha_composite(layer)
    return out


def badge(text, h):
    font = ImageFont.truetype(L.BLACK, int(h * 0.58))
    tw = font.getlength(text)
    w = int(tw + h * 0.9)
    k = 4
    big = Image.new("RGBA", (w * k, h * k), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle((0, 0, w * k - 1, h * k - 1), radius=h * k // 2,
                                          fill=L.MAGENTA if hasattr(L, "MAGENTA") else (230, 40, 120))
    b = big.resize((w, h), Image.LANCZOS)
    d = ImageDraw.Draw(b)
    bb = font.getbbox(text)
    d.text(((w - tw) / 2, (h - (bb[3] - bb[1])) / 2 - bb[1]), text, font=font, fill=(255, 255, 255))
    return b


def make(frame, out, text, badge_text=None, vertical=False, text_y=None, tilt=-4,
         color="yellow", focus=(0.5, 0.5), boost=1.12, logo=True, text_x=0.0, scale=1.0):
    W, H = (1080, 1920) if vertical else (1280, 720)
    img = cover(Image.open(frame).convert("RGB"), W, H, focus)
    img = ImageEnhance.Color(img).enhance(boost)
    img = ImageEnhance.Contrast(img).enhance(1.06).convert("RGBA")

    t = outlined_text(text, int((250 if vertical else 170) * scale), COLORS.get(color, color),
                      W * (0.88 if vertical else 0.62) * scale)
    t = t.rotate(tilt, resample=Image.BICUBIC, expand=True)
    if vertical:
        x, y = (W - t.width) // 2, int(H * (0.12 if text_y is None else text_y))
    else:
        x = int(W * 0.03 + text_x * (W * 0.94 - t.width))
        y = int(H * (0.05 if text_y is None else text_y))
    img.alpha_composite(t, (x, y))

    m = 24 if not vertical else 40
    lg = L.horizontal_transparent(150 if vertical else 110)
    if not logo:
        pass
    elif vertical:   # bottom centre, above Shorts' caption area
        img.alpha_composite(lg, ((W - lg.width) // 2, int(H * 0.87)))
    else:
        img.alpha_composite(lg, (W - lg.width - m, H - lg.height - m // 2))

    if badge_text:
        b = badge(badge_text, 84 if vertical else 58)
        if vertical:
            img.alpha_composite(b, ((W - b.width) // 2, int(H * 0.06)))
        else:
            img.alpha_composite(b, (m, m))
    img.convert("RGB").save(out, quality=92)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("frame")
    ap.add_argument("out")
    ap.add_argument("text", help=r"use \n for a line break")
    ap.add_argument("--badge")
    ap.add_argument("--vertical", action="store_true")
    ap.add_argument("--text-y", type=float)
    ap.add_argument("--tilt", type=float, default=-4)
    ap.add_argument("--color", default="yellow")
    ap.add_argument("--text-x", type=float, default=0.0, help="0 = left, 1 = right")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--no-logo", action="store_true")
    ap.add_argument("--focus", type=float, nargs=2, default=(0.5, 0.5))
    a = ap.parse_args()
    make(a.frame, a.out, a.text.replace("\\n", "\n"), a.badge, a.vertical, a.text_y,
         a.tilt, a.color, tuple(a.focus), logo=not a.no_logo, text_x=a.text_x, scale=a.scale)


if __name__ == "__main__":
    main()
