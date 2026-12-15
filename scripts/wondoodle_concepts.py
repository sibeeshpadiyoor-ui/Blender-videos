"""Four flat logo concepts for Wondoodle, each as a 1080px profile icon plus a
comparison sheet (icon in Instagram's circle + wordmark under it).

    python scripts/wondoodle_concepts.py [outdir]
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1] if len(sys.argv) > 1 else "branding/wondoodle/concepts"
BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
XBOLD = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
SS = 4                      # supersampling
N = 1080 * SS               # working canvas


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rounded(mask, r):
    """Round every corner of a hard mask by blurring and re-thresholding."""
    return mask.filter(ImageFilter.GaussianBlur(r)).point(lambda p: 255 if p > 127 else 0)


def fill(img, mask, color):
    img.paste(Image.new("RGBA", img.size, color + (255,)), (0, 0), mask)


def gradient(size, stops, angle=90):
    """Linear gradient; stops = [(pos, hex)], angle in degrees (90 = top->bottom)."""
    w, h = size
    small = Image.new("RGB", (256, 256))
    px = small.load()
    a = math.radians(angle)
    dx, dy = math.cos(a), math.sin(a)
    cols = [(p, rgb(c)) for p, c in stops]
    for y in range(256):
        for x in range(256):
            t = ((x / 255 - 0.5) * dx + (y / 255 - 0.5) * dy) / (abs(dx) * 0.5 + abs(dy) * 0.5) * 0.5 + 0.5
            t = min(max(t, 0), 1)
            for (p0, c0), (p1, c1) in zip(cols, cols[1:]):
                if p0 <= t <= p1:
                    k = (t - p0) / max(p1 - p0, 1e-6)
                    px[x, y] = tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
                    break
    return small.resize((w, h), Image.BICUBIC).convert("RGBA")


def eye(img, cx, cy, r, look=(0.25, 0.1), white="#FFFFFF", pupil="#1B1530"):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgb(white))
    pr = r * 0.52
    px, py = cx + look[0] * r * 0.9, cy + look[1] * r * 0.9
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=rgb(pupil))
    hr = pr * 0.32
    hx, hy = px - pr * 0.35, py - pr * 0.38
    d.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=(255, 255, 255))


def finish(img):
    return img.resize((1080, 1080), Image.LANCZOS)


# ------------------------------------------------------------------ concepts

def play_buddy():
    """A friendly play-button character: animation + fun in one shape."""
    img = Image.new("RGBA", (N, N), rgb("#FFF3E2") + (255,))
    m = Image.new("L", (N, N), 0)
    c, s = N / 2, N * 0.34
    pts = [(c - s * 0.80, c - s), (c - s * 0.80, c + s), (c + s * 0.95, c)]
    pts = [(x + N * 0.03, y) for x, y in pts]
    ImageDraw.Draw(m).polygon(pts, fill=255)
    m = rounded(m, N * 0.035)
    sh = m.filter(ImageFilter.GaussianBlur(N * 0.02))
    shadow = Image.new("RGBA", (N, N), rgb("#E0B48A") + (0,))
    shadow.putalpha(sh.point(lambda p: int(p * 0.55)))
    img.alpha_composite(shadow, (int(N * 0.012), int(N * 0.03)))
    body = gradient((N, N), [(0, "#FF8A4C"), (1, "#FF4D6D")], angle=60)
    img.paste(body, (0, 0), m)
    eye(img, int(c - N * 0.07), int(c - N * 0.06), int(N * 0.075), look=(0.35, 0.05))
    eye(img, int(c + N * 0.08), int(c - N * 0.06), int(N * 0.075), look=(0.35, 0.05))
    d = ImageDraw.Draw(img)
    w = int(N * 0.018)
    d.arc((c - N * 0.06, c - N * 0.02, c + N * 0.10, c + N * 0.12), 20, 160,
          fill=rgb("#1B1530"), width=w)
    return finish(img), ("#FF5A5F", "#FFF3E2")


def peek_eye():
    """Wordmark-led: the 'o' becomes a cartoon eye; icon is that eye alone."""
    img = gradient((N, N), [(0, "#14B8A6"), (1, "#0E7490")], angle=100)
    c = N / 2
    r = int(N * 0.30)
    d = ImageDraw.Draw(img)
    d.ellipse((c - r * 1.12, c - r * 1.12, c + r * 1.12, c + r * 1.12), fill=rgb("#0B3B47"))
    eye(img, int(c), int(c), r, look=(0.42, -0.18), pupil="#0B1B2B")
    star(d, c + r * 1.05, c - r * 1.05, N * 0.07, "#FFD166")
    return finish(img), ("#0E7490", "#E8FBF8")


def star(d, x, y, s, col):
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = s if i % 2 == 0 else s * 0.32
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=rgb(col))


def lowercase_a():
    """Modern app-style mark: chunky lowercase 'a' on a vibrant gradient."""
    img = gradient((N, N), [(0, "#7C3AED"), (0.55, "#EC4899"), (1, "#F59E0B")], angle=120)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(BLACK, int(N * 0.78))
    box = d.textbbox((0, 0), "a", font=f)
    x = (N - (box[2] - box[0])) / 2 - box[0]
    y = (N - (box[3] - box[1])) / 2 - box[1] - N * 0.01
    d.text((x, y), "a", font=f, fill=(255, 255, 255))
    star(d, N * 0.72, N * 0.27, N * 0.07, "#FFF7C2")
    return finish(img), ("#7C3AED", "#FFFFFF")


def mountain_a():
    """An 'A' that is also a mountain, with the sun rising through it."""
    img = gradient((N, N), [(0, "#1E1B4B"), (0.6, "#7C2D6B"), (1, "#F97316")], angle=90)
    d = ImageDraw.Draw(img)
    c = N / 2
    sr = N * 0.15
    d.ellipse((c - sr, N * 0.56 - sr, c + sr, N * 0.56 + sr), fill=rgb("#FFC857"))
    m = Image.new("L", (N, N), 0)
    md = ImageDraw.Draw(m)
    base, top = N * 0.88, N * 0.16
    md.polygon([(c, top), (c + N * 0.36, base), (c - N * 0.36, base)], fill=255)
    # cut-out counter so it reads as an "A" (sun shows through it)
    md.polygon([(c, N * 0.43), (c + N * 0.115, N * 0.66), (c - N * 0.115, N * 0.66)], fill=0)
    md.polygon([(c - N * 0.155, N * 0.735), (c + N * 0.155, N * 0.735),
                (c + N * 0.205, base), (c - N * 0.205, base)], fill=0)
    m = rounded(m, N * 0.012)
    mountain = gradient((N, N), [(0, "#FFF1E0"), (1, "#FFB37A")], angle=90)
    img.paste(mountain, (0, 0), m)
    # snow-cap line
    d.line([(c - N * 0.07, N * 0.335), (c - N * 0.02, N * 0.30), (c + N * 0.03, N * 0.34),
            (c + N * 0.075, N * 0.31)], fill=rgb("#FFFFFF"), width=int(N * 0.012), joint="curve")
    # hills in front
    hm = Image.new("L", (N, N), 0)
    hd = ImageDraw.Draw(hm)
    hd.ellipse((-N * 0.3, N * 0.83, N * 0.75, N * 1.4), fill=255)
    hd.ellipse((N * 0.35, N * 0.85, N * 1.3, N * 1.4), fill=255)
    img.paste(Image.new("RGBA", (N, N), rgb("#2A1240") + (255,)), (0, 0), hm)
    return finish(img), ("#1E1B4B", "#FFF1E0")


CONCEPTS = [
    ("1_play_buddy", "Play Buddy", play_buddy),
    ("2_peek_eye", "Peek Eye", peek_eye),
    ("3_lowercase_a", "Bold 'a'", lowercase_a),
    ("4_mountain_a", "Sunrise A", mountain_a),
]


def circle(img, size):
    im = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    mask = mask.resize((size, size), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    cw, ch = 460, 640
    sheet = Image.new("RGBA", (cw * 4, ch), rgb("#101218") + (255,))
    d = ImageDraw.Draw(sheet)
    fw = ImageFont.truetype(BLACK, 64)
    fl = ImageFont.truetype(XBOLD, 30)
    for i, (slug, label, fn) in enumerate(CONCEPTS):
        icon, (ink, paper) = fn()
        icon.convert("RGB").save(os.path.join(OUT, f"{slug}.png"))
        x0 = i * cw
        sheet.alpha_composite(circle(icon, 340), (x0 + 60, 40))
        sheet.alpha_composite(circle(icon, 64), (x0 + 60, 400))
        # wordmark chip in the concept's colours
        chip = Image.new("RGBA", (300, 96), rgb(paper) + (255,))
        cm = Image.new("L", (1200, 384), 0)
        ImageDraw.Draw(cm).rounded_rectangle((0, 0, 1199, 383), 120, fill=255)
        cm = cm.resize((300, 96), Image.LANCZOS)
        cd = ImageDraw.Draw(chip)
        tb = cd.textbbox((0, 0), "wondoodle", font=fw)
        cd.text(((300 - (tb[2] - tb[0])) / 2 - tb[0], (96 - (tb[3] - tb[1])) / 2 - tb[1]),
                "wondoodle", font=fw, fill=rgb(ink))
        sheet.paste(chip, (x0 + 140, 384), cm)
        d.text((x0 + 60, 540), f"{i + 1}. {label}", font=fl, fill=(235, 235, 240))
    sheet.convert("RGB").save(os.path.join(OUT, "wondoodle_concepts_sheet.png"))


if __name__ == "__main__":
    main()
